"""Test that relationships are saved on both contacts."""

import pytest

import custom_components.google_contacts_sync.writer as writer_module

from .test_writer import google, ws  # noqa: F401


def relations(google, contact_id):  # noqa: F811
    return [
        (r["person"], r.get("type", ""))
        for r in google.people[contact_id].get("relations", [])
    ]


@pytest.fixture
def family(google):  # noqa: F811
    return [
        google.add(f"{name} Muster") for name in ("Simon", "Anita", "Jacomo", "Conny")
    ]


async def save(ws, contact_id, *values, **more):  # noqa: F811
    result = await ws(
        "save",
        contact_id=contact_id,
        changes={"relations": [{"value": v, "type": t} for v, t in values], **more},
    )
    assert result["failed"] == []


async def test_added_changed_removed(ws, google, family):  # noqa: F811
    simon, anita, jacomo, conny = family
    await save(
        ws,
        simon,
        ("Anita Muster", "spouse"),
        ("Jacomo Muster", "child"),
        ("Conny Muster", "sister"),
        ("Somebody Else", "friend"),
    )
    assert relations(google, anita) == [("Simon Muster", "spouse")]
    assert relations(google, jacomo) == [("Simon Muster", "parent")]
    assert relations(google, conny) == [("Simon Muster", "sibling")]

    # Being more precise on one side changes nothing on the other.
    await save(ws, jacomo, ("Simon Muster", "father"))
    assert ("Jacomo Muster", "child") in relations(google, simon)
    # Taking it out on one side takes it out on the other.
    await save(ws, conny)
    assert ("Conny Muster", "sister") not in relations(google, simon)
    await save(ws, conny, ("Simon Muster", "sibling"))
    assert relations(google, simon)[-1] == ("Conny Muster", "sibling")

    # Another kind of relationship, and none any more
    await save(ws, anita, ("Simon Muster", "friend"))
    assert ("Anita Muster", "friend") in relations(google, simon)
    await save(ws, anita)
    assert "Anita Muster" not in dict(relations(google, simon))
    # What has nothing to do with them stays.
    assert ("Somebody Else", "friend") in relations(google, simon)


async def test_new_name(ws, google, family):  # noqa: F811
    simon, anita, *_ = family
    await save(ws, simon, ("Anita Muster", "spouse"))
    result = await ws("save", contact_id=anita, changes={"family_name": "Neu"})
    assert result["failed"] == []
    assert relations(google, simon) == [("Anita Neu", "spouse")]
    assert relations(google, anita) == [("Simon Muster", "spouse")]


async def test_same_names_are_left_alone(ws, google, family):  # noqa: F811
    simon, anita, *_ = family
    google.add("Simon Muster")
    await save(ws, simon, ("Anita Muster", "spouse"))
    # Which Simon would it be?
    assert relations(google, anita) == []
    assert (await ws("suggestions"))["relations"] == []


async def test_failure_is_reported(ws, google, family):  # noqa: F811
    simon, anita, *_ = family
    await ws("suggestions")
    await save(ws, simon)
    google.fail = f"{anita}:updateContact"
    result = await ws(
        "save",
        contact_id=simon,
        changes={"relations": [{"value": "Anita Muster", "type": "spouse"}]},
    )
    assert result == {"contact_id": simon, "failed": ["Anita Muster"]}
    google.fail = None
    # The missing side can be added later.
    [found] = (await ws("suggestions"))["relations"]
    assert [i["contact_id"] for i in found["items"]] == [anita]


async def test_add_missing_sides_and_undo(ws, google, family, monkeypatch):  # noqa: F811
    monkeypatch.setattr(writer_module, "WRITE_PAUSE", 0)
    simon, anita, jacomo, conny = family
    google.people[jacomo]["relations"] = [
        {"person": "Anita Muster", "type": "mother"},
        {"person": "Simon Muster", "type": "father"},
    ]
    google.people[simon]["relations"] = [
        {"person": "Anita Muster", "type": "spouse"},
        {"person": "Conny Muster", "type": "sister"},
    ]
    google.people[conny]["relations"] = [{"person": "Nina", "type": "friend"}]
    for contact_id in family:
        google.touch(google.people[contact_id])
    [found] = (await ws("suggestions"))["relations"]
    assert {
        (i["contact_id"], i["original"], i["relation"]) for i in found["items"]
    } == {
        (anita, "Jacomo Muster", "child"),
        (anita, "Simon Muster", "spouse"),
        (simon, "Jacomo Muster", "child"),
        (conny, "Simon Muster", "sibling"),
        # Neutral from now on
        (jacomo, "Anita Muster", "parent"),
        (jacomo, "Simon Muster", "parent"),
        (simon, "Conny Muster", "sibling"),
    }
    result = await ws("address_apply", batch="c" * 32, items=found["items"])
    assert result == {"done": 4, "skipped": 0}
    assert relations(google, conny) == [("Nina", "friend"), ("Simon Muster", "sibling")]
    assert relations(google, jacomo) == [
        ("Anita Muster", "parent"),
        ("Simon Muster", "parent"),
    ]
    assert relations(google, simon) == [
        ("Anita Muster", "spouse"),
        ("Conny Muster", "sibling"),
        ("Jacomo Muster", "child"),
    ]
    result = await ws("suggestions")
    assert result["relations"] == []
    [undo] = result["undo"]
    assert undo["action"] == "relations"
    await ws("undo", backup_id=undo["id"])
    assert relations(google, anita) == []
    assert relations(google, conny) == [("Nina", "friend")]
    assert relations(google, jacomo)[0] == ("Anita Muster", "mother")

    [found] = (await ws("suggestions"))["relations"]
    await ws("address_ignore", keys=[i["key"] for i in found["items"]])
    assert (await ws("suggestions"))["relations"] == []


async def test_colleagues(ws, google, family):  # noqa: F811
    simon, anita, *_ = family
    await save(ws, simon, ("Anita Muster", "colleague"))
    assert relations(google, anita) == [("Simon Muster", "colleague")]
