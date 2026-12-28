"""Test finding duplicates."""

import pytest

from custom_components.google_contacts_sync.contact import parse
from custom_components.google_contacts_sync.matching import (
    LIKELY,
    SAME_NUMBER,
    SURE,
    account_differences,
    duplicates,
    pair_key,
    photo_suggestions,
    same_people,
    same_phone,
)

from .conftest import person


def contact(number, name, phones=(), emails=(), birthday=None, **extra):
    date = {}
    if birthday:
        date = {
            "birthdays": [
                {"date": dict(zip(("year", "month", "day"), birthday, strict=True))}
            ]
        }
    return (
        parse(
            person(
                number,
                name,
                phoneNumbers=[{"value": p} for p in phones],
                emailAddresses=[{"value": e} for e in emails],
                **date,
            )
        )
        | extra
    )


@pytest.mark.parametrize(
    ("one", "two", "same"),
    [
        ("0171 1234567", "+49 171 1234567", True),
        ("0049 (0)171/1234567", "+491711234567", True),
        ("08331 9412", "+49 8331 9412", True),
        ("0171 1234567", "0172 1234567", False),
        ("110", "110", False),
    ],
)
def test_phones(one, two, same):
    assert same_phone(one, two) is same


@pytest.mark.parametrize(
    ("one", "two", "score"),
    [
        (
            ("Jörg Müller", ["0171 1234567"]),
            ("Joerg Mueller", ["+49171 1234567"]),
            SURE,
        ),
        (("Dr. Erika Muster",), ("Muster Erika",), LIKELY),
        (("Erika", ["0171 1234567"]), ("Erika Muster", ["0171 1234567"]), LIKELY),
        (
            ("Erika Muster", ["0171 1234567"]),
            ("Erika Mustre", ["0171 1234567"]),
            LIKELY,
        ),
        # A family's shared number
        (
            ("Erika Muster", ["0171 1234567"]),
            ("Max Muster", ["0171 1234567"]),
            SAME_NUMBER,
        ),
        (("Erika",), ("Erika",), 0),
        # Father and son
        (("Max Muster", [], [], (1950, 1, 2)), ("Max Muster", [], [], (1980, 1, 2)), 0),
        (("Max Muster", [], [], (1950, 1, 2)), ("Max Muster", [], [], (0, 1, 2)), SURE),
    ],
)
def test_pairs(one, two, score):
    found = duplicates([contact(1, *one), contact(2, *two)], set())
    assert [g["score"] for g in found] == ([score] if score else [])


def test_groups_and_dismissed():
    people = [contact(i, "Erika Muster", ["0171 1234567"]) for i in (1, 2, 3)]
    assert duplicates(people, set())[0]["ids"] == [
        "people/c1",
        "people/c2",
        "people/c3",
    ]
    left = duplicates(people, {pair_key("people/c1", "people/c2")})
    assert all(not {"people/c1", "people/c2"} <= set(g["ids"]) for g in left)
    switchboard = [contact(i, f"Erika{i} Muster", ["0171 1234567"]) for i in range(9)]
    assert duplicates(switchboard, set()) == []


def test_photos():
    a = contact(1, "Erika Muster", source={"entry_id": "a"})
    b = contact(
        2, "Erika Muster", source={"entry_id": "b"}, photo="https://x/p", own_photo=True
    )
    [found] = photo_suggestions([a, b])
    assert (found["contact_id"], found["from_contact_id"]) == ("people/c1", "people/c2")
    assert photo_suggestions([a | {"own_photo": True}, b]) == []


def test_account_differences():
    a = contact(
        1, "Erika Muster", ["0171 1234567"], [], (0, 2, 3), source={"entry_id": "a"}
    )
    a["addresses"] = [{"value": "12 Beispielstrasse, 12345 Ort, DE", "type": "home"}]
    b = contact(
        2,
        "Erika Muster",
        ["+49 171 1234567", "030 5555555"],
        ["e@example.com"],
        (1980, 2, 3),
        source={"entry_id": "b"},
    )
    b["addresses"] = [
        {"value": "Beispielstr. 12, 12345 Ort", "type": ""},
        {"value": "Weg 2, 54321 Dorf", "type": "work"},
    ]
    b |= {
        "photo": "https://x/p",
        "own_photo": True,
        "company": "Beispiel",
        "note": "private",
    }
    [found] = account_differences([a, b], {"a", "b"}, set())
    one, two = found["sides"]
    one["missing"]["addresses"] = [
        {k: a[k] for k in ("value", "type")} for a in one["missing"]["addresses"]
    ]
    assert one["missing"] == {
        "phones": [{"value": "030 5555555", "type": ""}],
        "emails": [{"value": "e@example.com", "type": ""}],
        "addresses": [{"value": "Weg 2, 54321 Dorf", "type": "work"}],
        "birthday": "1980-02-03",
        "company": "Beispiel",
        "photo": "https://x/p",
    }
    assert two["missing"] == {}
    assert account_differences([a, b], {"a", "b"}, {found["ignore"]}) == []
    b["emails"].append({"value": "new@example.com", "type": ""})
    assert account_differences([a, b], {"a", "b"}, {found["ignore"]})
    assert account_differences([a, b], {"a", "b"}, {pair_key(a["id"], b["id"])}) == []
    assert account_differences([a, b], {"b"}, set()) == []
    assert (
        account_differences([a, b | {"source": {"entry_id": "a"}}], {"a"}, set()) == []
    )


def test_job_title_joins_company():
    from custom_components.google_contacts_sync.changes import merged

    one = person(1, "Erika Muster", organizations=[{"name": "Beispiel"}])
    two = person(2, "Erika Muster", organizations=[{"title": "Chefin"}])
    assert merged([one, two], None)["organizations"] == [
        {"name": "Beispiel", "title": "Chefin"}
    ]
    three = person(
        3, "Erika Muster", organizations=[{"name": "Andere", "title": "Rat"}]
    )
    assert len(merged([three, two], None)["organizations"]) == 2


def test_same_people():
    a = contact(1, "Erika Muster", source={"entry_id": "a"})
    b = contact(2, "Muster, Erika", source={"entry_id": "b"}) | {
        "given_name": "Erika",
        "family_name": "Muster",
    }
    [[one, two]] = same_people([a, b], set())
    assert {one["contact_id"], two["contact_id"]} == {a["id"], b["id"]}
    assert same_people([a, b], {pair_key(a["id"], b["id"])}) == []
    # Which of the two is it?
    c = contact(3, "Erika Muster", source={"entry_id": "b"})
    assert same_people([a, b, c], set()) == []
    assert same_people([b, c], set()) == []


def test_what_is_the_same_person():
    from custom_components.google_contacts_sync.matching import compare

    phone, mail = ["0171 1234567"], ["e@example.com"]

    def score(one, two):
        return compare(contact(1, *one), contact(2, *two))[0]

    # A shared family phone alone is no proof.
    assert score(("Erika Muster", phone), ("Max Muster", phone)) == 0
    assert score(("Erika Muster", phone), ("Erika", phone)) == LIKELY
    assert score(("Erika Muster", phone), ("Erika Mustre", phone)) == LIKELY
    assert score(("", phone), ("Erika Muster", phone)) == LIKELY
    assert score(("Erika Muster", (), mail), ("Erika Muster", (), mail)) == SURE
    assert score(("Erika", ()), ("Erika", ())) == 0
    different = (1980, 1, 1), (1981, 1, 1)
    assert (
        score(
            ("Erika Muster", phone, (), different[0]),
            ("Erika Muster", phone, (), different[1]),
        )
        == 0
    )


def test_links_are_compared():
    a = contact(1, "Erika Muster", source={"entry_id": "a"})
    b = contact(2, "Erika Muster", source={"entry_id": "b"})
    a["links"] = [{"value": "https://www.example.com/erika/", "type": ""}]
    b["links"] = [{"value": "example.com/erika", "type": ""}]
    assert account_differences([a, b], {"a", "b"}, set()) == []
    b["links"].append({"value": "https://example.org", "type": ""})
    [found] = account_differences([a, b], {"a", "b"}, set())
    assert found["sides"][0]["missing"] == {
        "links": [{"value": "https://example.org", "type": ""}]
    }


def test_weak_links_do_not_join_groups():
    phone = ["0171 1234567"]
    people = [
        contact(1, "Erika Muster", phone),
        contact(2, "Erika Muster", phone),
        contact(3, "Erika", phone),
    ]
    [group] = duplicates(people, set())
    assert group["ids"] == ["people/c1", "people/c2"]


def test_aliases_count_as_names():
    a = contact(1, "Veronika Muster", source={"entry_id": "a"}, aliases=["Vroni"])
    b = contact(2, "Vroni Muster", source={"entry_id": "b"})
    assert len(same_people([a, b], set())) == 1
    # A nickname alone, or with another family name, says nothing.
    c = contact(3, "Vroni Beispiel", source={"entry_id": "b"})
    d = contact(4, "Vroni", source={"entry_id": "b"})
    assert same_people([a, c, d], set()) == []


def test_short_names():
    from custom_components.google_contacts_sync.matching import compare

    phone, born = ["0171 1234567"], (1990, 6, 1)
    steffi = contact(1, "Steffi Muster", phone, (), born, source={"entry_id": "a"})
    long = contact(2, "Stephanie Muster", phone, (), born, source={"entry_id": "b"})
    assert compare(steffi, long) == (SURE, ["name", "phone", "birthday"])
    assert len(same_people([steffi, long], set())) == 1
    # Without anything in common, two forms of a name are two people.
    assert compare(steffi, contact(3, "Stephanie Muster"))[0] == 0
    assert compare(steffi, contact(3, "Stephanie Beispiel", phone))[0] == 0
    # A family's number is not enough for different names, being born together is a hint.
    assert compare(steffi, contact(3, "Max Muster", phone))[0] == 0
    assert compare(steffi, contact(3, "Tiffany Muster", phone, (), born))[0] == LIKELY


def test_forms_of_names():
    from custom_components.google_contacts_sync.matching import name_words
    from custom_components.google_contacts_sync.nicknames import same_first_name

    def same(one, two):
        return same_first_name(name_words(one), name_words(two))

    assert same("Günther", "Gunter")
    assert same("Vroni", "Veronika")
    assert same("Bill", "William")
    assert not same("Max", "Moritz")
    assert not same("Xyz", "Xyz")


def test_only_identical_contacts_are_one_entry():
    phone = ["0171 1234567"]
    a = contact(1, "Steffi Muster", phone, source={"entry_id": "a"})
    b = contact(2, "Stephanie Muster", phone, source={"entry_id": "b"})

    def joined():
        return len(same_people([a, b], set(), only_identical=True)) == 1

    [found] = account_differences([a, b], {"a", "b"}, set())
    assert found["differs"] == {"name": ["Steffi Muster", "Stephanie Muster"]}
    assert not joined()
    b |= {"given_name": "Steffi", "name": "Steffi Muster"}
    assert joined()
    # What is personal doesn't count.
    a |= {"note": "x", "labels": ["y"]}
    # Somebody only one account knows
    a["relations"] = [{"value": "z", "type": ""}]
    assert joined()
    b["aliases"] = ["Tiffy"]
    assert not joined()
    a["aliases"] = ["tiffy"]
    assert joined()
    a["job_title"], b["job_title"] = "Chefin", "Leiterin"
    [found] = account_differences([a, b], {"a"}, set())
    assert found["differs"] == {"job_title": ["Chefin", "Leiterin"]}
    assert account_differences([a, b], set(), set()) == []
    assert account_differences([a, b], {"a"}, {found["ignore"]}) == []
    b["job_title"] = "Chefin"

    # Two photos: unknown at first, then different, or a copy
    a |= {
        "photo": "https://x/1",
        "own_photo": True,
        "photo_time": None,
        "photo_id": None,
    }
    b |= {
        "photo": "https://x/2",
        "own_photo": True,
        "photo_time": None,
        "photo_id": None,
    }
    assert not joined()
    assert account_differences([a, b], {"a", "b"}, set()) == []
    a |= {"photo_time": 0.0, "photo_id": "one"}
    b |= {"photo_time": 0.0, "photo_id": "two"}
    [found] = account_differences([a, b], {"a", "b"}, set())
    assert found["differs"] == {"photo": ["https://x/1", "https://x/2"]}
    b["photo_id"] = "one"
    assert account_differences([a, b], {"a", "b"}, set()) == []
    assert joined()


def test_relationships_between_people_in_both_accounts():
    def both(number, name, there=None):
        one = contact(number, name, source={"entry_id": "a"})
        phone = [f"0171 1234{number:03}"]
        one = contact(number, name, phone, source={"entry_id": "a"})
        two = contact(number + 100, there or name, phone, source={"entry_id": "b"})
        return one, two

    steffi, stephanie = both(1, "Steffi Muster", "Stephanie Muster")
    max_a, max_b = both(2, "Max Muster")
    only = contact(3, "Nina Nur", source={"entry_id": "a"})
    people = [steffi, stephanie, max_a, max_b, only]
    max_a["relations"] = [
        {"value": "Steffi Muster", "type": "spouse"},
        {"value": "Nina Nur", "type": "friend"},
        {"value": "Somebody", "type": "friend"},
    ]

    def missing():
        return {
            side["contact_id"]: side["missing"].get("relations")
            for found in account_differences(people, {"a", "b"}, set())
            for side in found["sides"]
            if side["missing"]
        }

    # With the name that the other account uses
    assert missing() == {max_b["id"]: [{"value": "Stephanie Muster", "type": "spouse"}]}
    assert same_people(people, set(), only_identical=True) == []
    max_b["relations"] = [{"value": "Stephanie Muster", "type": "spouse"}]
    assert missing() == {}
    assert len(same_people(people, set(), only_identical=True)) == 1
    # Which of the two is it?
    max_b["relations"] = []
    people.append(contact(4, "Steffi Muster", source={"entry_id": "a"}))
    assert missing() == {}


def test_ibans_are_compared():
    a = contact(1, "Erika Muster", source={"entry_id": "a"}, ibans=["DE1"])
    b = contact(2, "Erika Muster", source={"entry_id": "b"}, ibans=[])
    [found] = account_differences([a, b], {"a", "b"}, set())
    assert [s["missing"] for s in found["sides"]] == [{}, {"ibans": ["DE1"]}]
    # Hidden ones neither count nor show.
    for hidden in (a | {"ibans": None}, b), (a, b | {"ibans": None}):
        assert account_differences(list(hidden), {"a", "b"}, set()) == []
        assert len(same_people(list(hidden), set(), only_identical=True)) == 1


def test_pairs_chosen_by_the_user():
    a = contact(1, "Moni", birthday=(1980, 1, 2), source={"entry_id": "a"})
    b = contact(2, "Monika Lodd", birthday=(1981, 1, 2), source={"entry_id": "b"})
    c = contact(3, "Mo", source={"entry_id": "a"})
    # Has the name, but was not chosen
    d = contact(4, "Moni Lodd", source={"entry_id": "a"})
    b["aliases"] = ["Moni"]
    people = [a, b, c, d]
    link = {pair_key(a["id"], b["id"])}
    assert not any(
        {s["contact_id"] for s in g["sides"]} == {a["id"], b["id"]}
        for g in account_differences(people, {"a", "b"}, set())
    )
    [found] = [
        g
        for g in account_differences(people, {"a", "b"}, set(), link)
        if g["reasons"] == ["chosen"]
    ]
    assert found["differs"]["birthday"] == ["1980-01-02", "1981-01-02"]
    [pair] = same_people(people, set(), linked=link)
    assert {x["contact_id"] for x in pair} == {a["id"], b["id"]}
    [group] = duplicates([a, c], set(), {pair_key(a["id"], c["id"])})
    assert (group["ids"], group["reasons"]) == ([a["id"], c["id"]], ["chosen"])
    # One of them is gone.
    assert duplicates([a], set(), {pair_key(a["id"], c["id"])}) == []


def test_same_number_is_always_listed():
    a = contact(1, "Laura Alt", ["0171 1234567"], source={"entry_id": "a"})
    b = contact(2, "Timo Bach", ["+49 171 1234567"], source={"entry_id": "a"})
    [group] = duplicates([a, b], set())
    assert (group["ids"], group["reasons"]) == ([a["id"], b["id"]], ["phone"])
    assert group["score"] < 1
    assert duplicates([a, b], {pair_key(a["id"], b["id"])}) == []

    # The other account's Laura has another name by now.
    other = contact(3, "Laura Neu", ["0171 1234567"], source={"entry_id": "b"})
    [found] = account_differences([a, other], {"a", "b"}, set())
    assert found["score"] < 1
    # Nobody's photo is offered to someone who only shares the number,
    other |= {"photo": "https://x/p", "own_photo": True}
    assert photo_suggestions([a, other]) == []
    # and nobody becomes one entry with them.
    assert same_people([a, other], set()) == []
    # Timo is in the other account himself, so there he is not taken for Laura.
    timo = contact(4, "Timo Bach", ["0171 1234567"], source={"entry_id": "b"})
    pairs = [
        {s["contact_id"] for s in g["sides"]}
        for g in account_differences([a, b, other, timo], {"a", "b"}, set())
    ]
    assert pairs == [{a["id"], other["id"]}]


def test_same_number_does_not_join_groups():
    a = contact(1, "Erika Muster", ["0171 1234567"])
    b = contact(2, "Erika Muster", ["0171 1234567"])
    c = contact(3, "Max Muster", ["0171 1234567"])
    [group] = duplicates([a, b, c], set())
    assert group["ids"] == [a["id"], b["id"]]
    # One number each with two others, and another birthday
    b = contact(2, "Nina Muster", ["0171 1234567", "030 5555555"], [], (1980, 1, 2))
    c = contact(3, "Max Muster", ["030 5555555"], [], (1990, 1, 2))
    assert [g["ids"] for g in duplicates([a, b, c], set())] == [
        [a["id"], b["id"]],
        [b["id"], c["id"]],
    ]


def test_second_first_name():
    a = contact(1, "Armin Leonhard Muster", birthday=(2019, 4, 27))
    a |= {
        "given_name": "Armin Leonhard",
        "family_name": "Muster",
        "source": {"entry_id": "a"},
    }
    b = contact(2, "Armin Muster", birthday=(2019, 4, 27), source={"entry_id": "b"})
    [found] = account_differences([a, b], {"a", "b"}, set())
    assert found["differs"] == {"name": ["Armin Leonhard Muster", "Armin Muster"]}
    assert same_people([a, b], set(), only_identical=True) == []
    # Two different ones are two people.
    b = contact(2, "Armin Paul Muster", source={"entry_id": "b"})
    b |= {"given_name": "Armin Paul", "family_name": "Muster"}
    assert account_differences([a, b], {"a", "b"}, set()) == []


def test_typing_error_and_the_same_birthday():
    a = contact(1, "Nicole Muster", birthday=(1990, 11, 24))
    b = contact(2, "Nicole Mustr", birthday=(0, 11, 24))
    [group] = duplicates([a, b], set())
    assert group["reasons"] == ["similar_name", "birthday"]
