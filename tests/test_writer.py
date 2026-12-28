"""Test writing against a small imitation of Google."""

import base64
import copy
from unittest.mock import patch

import pytest

from custom_components.google_contacts_sync.api import ApiError, PeopleApi
from custom_components.google_contacts_sync.changes import SINGLE_FIELDS
from custom_components.google_contacts_sync.const import DOMAIN

JPEG = b"\xff\xd8\xff-photo"
WORK = {"contactGroupMembership": {"contactGroupResourceName": "contactGroups/work"}}
MINE = {
    "contactGroupMembership": {"contactGroupResourceName": "contactGroups/myContacts"}
}


class Google:
    """Checks what the real API checks."""

    def __init__(self):
        self.people = {}
        self.count = 0
        self.fail = None
        self.log = []

    def add(self, name, **fields):
        given, _, family = name.partition(" ")
        body = {
            "names": [{"givenName": given, "familyName": family}],
            "memberships": [MINE],
        }
        return self.create(body | fields)["resourceName"]

    def touch(self, person):
        self.count += 1
        person["etag"] = f"e{self.count}"
        person["metadata"] = {
            "sources": [{"type": "CONTACT", "id": "x", "updateTime": f"t{self.count}"}]
        }
        for name in person.get("names", []):
            name["displayName"] = (
                f"{name.get('givenName', '')} {name.get('familyName', '')}".strip()
            )
        for values in list(person.values()):
            if isinstance(values, list):
                for i, value in enumerate(values):
                    value["metadata"] = {
                        "primary": i == 0,
                        "source": {"type": "CONTACT"},
                    }
        return copy.deepcopy(person)

    def check(self, body):
        for field in SINGLE_FIELDS:
            assert len(body.get(field, [])) <= 1, field
        assert "metadata" not in str({k: v for k, v in body.items() if k != "metadata"})
        assert "displayName" not in str(body.get("names"))

    def create(self, body):
        self.check(body)
        self.count += 1
        contact_id = f"people/n{self.count}"
        self.people[contact_id] = copy.deepcopy(body) | {"resourceName": contact_id}
        self.people[contact_id].setdefault("memberships", [copy.deepcopy(MINE)])
        return self.touch(self.people[contact_id])

    async def request(self, api, method, path, params=None, body=None):
        self.log.append((method, path))
        if self.fail and self.fail in path:
            raise ApiError("no")
        if path == "people/me/connections":
            return {
                "connections": copy.deepcopy(list(self.people.values())),
                "nextSyncToken": "s",
            }
        if path == "contactGroups":
            return {}
        if path == "people:batchGet":
            ids = [v for k, v in params if k == "resourceNames"]
            return {
                "responses": [
                    {
                        "requestedResourceName": i,
                        "person": copy.deepcopy(self.people[i]),
                    }
                    for i in ids
                    if i in self.people
                ]
            }
        if path == "people:createContact":
            return self.create(body)
        contact_id, _, action = path.partition(":")
        person = self.people[contact_id]
        if action == "updateContact":
            assert body["etag"] == person["etag"]
            assert body["metadata"]["sources"]
            fields = params["updatePersonFields"].split(",")
            assert "memberships" not in fields or body["memberships"]
            self.check(body)
            for field in fields:
                person[field] = copy.deepcopy(body[field])
            return self.touch(person)
        if action == "updateContactPhoto":
            data = base64.b64decode(body["photoBytes"])
            person["photos"] = [{"url": "https://photos/" + data.hex() + "=s100"}]
            return {"person": self.touch(person)}
        if action == "deleteContactPhoto":
            person["photos"] = []
            return {"person": self.touch(person)}
        assert action == "deleteContact"
        del self.people[contact_id]
        return {}

    async def download(self, api, url):
        return bytes.fromhex(url.split("/")[-1].split("=")[0])


@pytest.fixture
def google():
    fake = Google()

    async def request(api, *args, **kwargs):
        return await fake.request(api, *args, **kwargs)

    async def download(api, url):
        return await fake.download(api, url)

    with (
        patch.object(PeopleApi, "_request", request),
        patch.object(PeopleApi, "async_download_photo", download),
    ):
        yield fake


@pytest.fixture
def ws(hass, hass_ws_client, make_entry, google):
    """Set up the account and return a function that sends commands."""
    entry = make_entry()

    class Ws:
        client = None

        async def __call__(self, command, **data):
            if self.client is None:
                await hass.config_entries.async_setup(entry.entry_id)
                await hass.async_block_till_done()
                self.client = await hass_ws_client(hass)
            if command != "suggestions":
                data = {"entry_id": entry.entry_id} | data
            await self.client.send_json_auto_id({"type": f"{DOMAIN}/{command}", **data})
            answer = await self.client.receive_json()
            return answer["result"] if answer["success"] else answer["error"]["code"]

    ws = Ws()
    ws.entry = entry
    return ws


async def names(hass):
    result = await hass.services.async_call(
        DOMAIN, "search", {}, blocking=True, return_response=True
    )
    return [c["name"] for c in result["contacts"]]


async def test_create_edit(hass, ws, google):
    saved = await ws(
        "save",
        changes={
            "given_name": "Erika",
            "family_name": "Muster",
            "birthday": "--02-03",
            "phones": [{"value": "0171 1", "type": "mobile"}, {"value": " "}],
        },
    )
    contact_id = saved["contact_id"]
    assert await names(hass) == ["Erika Muster"]
    person = google.people[contact_id]
    assert person["birthdays"][0]["date"] == {"month": 2, "day": 3}
    assert len(person["phoneNumbers"]) == 1
    # Details this integration doesn't show survive an edit.
    person["names"][0]["middleName"] = "Maria"
    person["organizations"] = [{"name": "Old", "department": "IT"}]
    person["addresses"] = [
        {"formattedValue": "Weg 1\n12345 Ort", "city": "Ort", "type": "home"}
    ]
    google.touch(person)
    seen = person["metadata"]["sources"][0]["updateTime"]
    await ws(
        "save",
        contact_id=contact_id,
        seen=seen,
        changes={
            "family_name": "Neu",
            "company": "New",
            "addresses": [
                {"value": "Weg 1, 12345 Ort", "type": "work"},
                {"value": "Weg 2"},
            ],
        },
    )
    person = google.people[contact_id]
    assert person["names"][0]["middleName"] == "Maria"
    assert person["names"][0]["familyName"] == "Neu"
    assert person["organizations"][0]["department"] == "IT"
    assert person["addresses"][0]["city"] == "Ort"
    assert person["addresses"][0]["type"] == "work"
    assert person["addresses"][1]["formattedValue"] == "Weg 2"
    assert person["phoneNumbers"][0]["value"] == "0171 1"
    # An address in parts: what isn't shown stays, the old full text goes.
    person["addresses"][0] |= {
        "poBox": "7",
        "countryCode": "DE",
        "streetAddress": "Weg 1",
    }
    google.touch(person)
    await ws(
        "save",
        contact_id=contact_id,
        changes={
            "addresses": [
                {
                    "value": "",
                    "original": "Weg 1, 12345 Ort",
                    "street": "Weg 3",
                    "postal_code": "54321",
                    "city": "Dorf",
                    "country": "DE",
                    "type": "home",
                },
                {"value": "Weg 2"},
                {"value": "", "street": " "},
            ]
        },
    )
    person = google.people[contact_id]
    assert {k: v for k, v in person["addresses"][0].items() if k != "metadata"} == {
        "poBox": "7",
        "countryCode": "DE",
        "streetAddress": "Weg 3",
        "postalCode": "54321",
        "city": "Dorf",
        "country": "DE",
        "type": "home",
    }
    assert len(person["addresses"]) == 2
    await ws(
        "save",
        contact_id=contact_id,
        changes={
            "links": [{"value": "instagram.com/x", "type": "profile"}],
            "relations": [{"value": "Max Muster", "type": "spouse"}],
        },
    )
    person = google.people[contact_id]
    assert person["urls"][0]["value"] == "instagram.com/x"
    assert (person["relations"][0]["person"], person["relations"][0]["type"]) == (
        "Max Muster",
        "spouse",
    )
    # Someone else was faster.
    assert (
        await ws("save", contact_id=contact_id, seen=seen, changes={"note": "x"})
        == "changed_meanwhile"
    )
    assert "biographies" not in person
    assert await ws("save", changes={}) == "failed"
    assert (await ws("save", changes={"birthday": "nonsense"})) == "invalid_format"


async def test_merge_and_undo(hass, ws, google):
    one = google.add(
        "Erika Muster",
        phoneNumbers=[{"value": "0171 1234567"}],
        biographies=[{"value": "A"}],
        birthdays=[{"date": {"month": 2, "day": 3}}],
        userDefined=[{"key": "k", "value": "1"}],
        emailAddresses=[{"value": "e@example.com"}],
    )
    two = google.add(
        "Erika M",
        phoneNumbers=[
            {"value": "+49 171 1234567", "type": "mobile"},
            {"value": "030 5555555"},
        ],
        biographies=[{"value": "B"}],
        birthdays=[{"date": {"year": 1980, "month": 2, "day": 3}}],
        relations=[{"person": "Max", "type": "partner"}],
        memberships=[WORK],
    )
    google.people[two]["photos"] = [{"url": "https://photos/" + JPEG.hex() + "=s100"}]
    google.touch(google.people[two])
    before = copy.deepcopy(google.people)

    found = await ws("suggestions")
    # "M" is not the same word, so only the number is the same.
    assert [g["score"] for g in found["duplicates"]] == [0.5]
    preview = await ws("merge_preview", ids=[one, two], name_from=two)
    assert google.people == before
    assert preview["contact"]["name"] == "Erika M"
    assert [p["value"] for p in preview["contact"]["phones"]] == [
        "+49 171 1234567",
        "030 5555555",
    ]
    assert preview["contact"]["birthday"] == "1980-02-03"
    assert [p["id"] for p in preview["photos"]] == [two]

    merged = await ws("merge", ids=[one, two], seen=preview["seen"], name_from=one)
    [person] = google.people.values()
    assert person["resourceName"] == merged["contact_id"] == one
    assert person["names"][0]["familyName"] == "Muster"
    assert person["biographies"][0]["value"] == "A\n\nB"
    assert person["userDefined"][0]["value"] == "1"
    assert person["relations"][0]["person"] == "Max"
    assert len(person["memberships"]) == 2
    assert JPEG.hex() in person["photos"][0]["url"]
    assert await names(hass) == ["Erika Muster"]

    [undo] = (await ws("suggestions"))["undo"]
    assert undo["action"] == "merge"
    assert await ws("undo", backup_id=undo["id"]) is None
    assert sorted(await names(hass)) == ["Erika M", "Erika Muster"]
    old = google.people[one]
    assert [p["value"] for p in old["phoneNumbers"]] == ["0171 1234567"]
    assert old["biographies"][0]["value"] == "A"
    assert old["photos"] == []
    assert old["relations"] == []
    new = next(p for i, p in google.people.items() if i != one)
    assert JPEG.hex() in new["photos"][0]["url"]
    assert (
        new["memberships"][0]["contactGroupMembership"]
        == WORK["contactGroupMembership"]
    )
    assert (await ws("suggestions"))["undo"] == []


async def test_merge_never_loses_contacts(hass, ws, google):
    one, two = (
        google.add("Erika Muster", nicknames=[{"value": "x"}]),
        google.add("Erika Muster", nicknames=[{"value": "y"}]),
    )
    found = await ws("suggestions")
    assert found["duplicates"][0]["ids"] == sorted([one, two])
    seen = (await ws("merge_preview", ids=[one, two]))["seen"]
    google.fail = "updateContact"
    assert await ws("merge", ids=[one, two], seen=seen) == "google_error"
    assert len(google.people) == 2
    google.fail = None
    # Undoing a merge that failed halfway creates no copies.
    await ws("undo", backup_id=(await ws("suggestions"))["undo"][0]["id"])
    assert len(google.people) == 2
    google.touch(google.people[two])
    assert await ws("merge", ids=[one, two], seen=seen) == "changed_meanwhile"
    assert len(google.people) == 2
    assert await ws("merge", ids=[one, one], seen=seen) == "failed"
    assert found["accounts"] == []
    pair = "|".join(sorted((one, two)))
    assert await ws("ignore", key=f"keep:{pair}:{'0' * 16}") is None
    assert await ws("ignore", key=f"keep:people/x|people/y:{'0' * 16}") == "failed"
    assert await ws("dismiss", ids=["people/x", "people/y"]) == "failed"
    assert await ws("ignore", key="other") == "invalid_format"
    await ws("dismiss", ids=[one, two])
    assert (await ws("suggestions"))["duplicates"] == []
    # Choosing them by hand counts more, until they are dismissed again.
    assert await ws("link", ids=[one, "people/x"]) == "failed"
    assert await ws("link", ids=[one, one]) == "invalid_format"
    assert await ws("link", ids=[one, two]) is None
    [group] = (await ws("suggestions"))["duplicates"]
    assert group["reasons"] == ["chosen"]
    await ws("dismiss", ids=[one, two])
    assert (await ws("suggestions"))["duplicates"] == []


async def test_delete_photo_permission(hass, ws, google, hass_admin_user):
    contact_id = google.add("Erika Muster")
    data = base64.b64encode(JPEG).decode()
    assert await ws("photo", contact_id=contact_id, data=data) is None
    assert await ws("photo", contact_id=contact_id, data="PHN2Zz4=") == "failed"
    other = google.add("Max Muster")
    source = {"entry_id": ws.entry.entry_id, "contact_id": contact_id}
    assert await ws("photo", contact_id=other, **{"from": source}) is None
    assert JPEG.hex() in google.people[other]["photos"][0]["url"]
    assert await ws("photo", contact_id=other, remove=True) is None
    assert google.people[other]["photos"] == []
    assert await ws("delete", contact_id=contact_id) is None
    assert await names(hass) == ["Max Muster"]
    [undo] = (await ws("suggestions"))["undo"]
    await ws("undo", backup_id=undo["id"])
    assert await names(hass) == ["Erika Muster", "Max Muster"]

    hass_admin_user.groups = []
    assert await ws("delete", contact_id=other) == "unauthorized"
    assert (await ws("suggestions"))["undo"] == []
    hass.states.async_set("person.jane", "home", {"user_id": hass_admin_user.id})
    hass.config_entries.async_update_entry(ws.entry, options={"person": "person.jane"})
    assert await ws("delete", contact_id=other) is None


async def test_what_is_refused(hass, ws, google):
    contact_id = google.add("Erika Muster")
    assert await ws("save", changes={}) == "failed"
    assert await ws("photo", contact_id=contact_id) == "failed"
    assert await ws("photo", contact_id=contact_id, data="not base64!") == "failed"
    other = {"entry_id": "other", "contact_id": contact_id}
    assert await ws("photo", contact_id=contact_id, **{"from": other}) == "failed"
    source = {"entry_id": ws.entry.entry_id, "contact_id": contact_id}
    assert await ws("photo", contact_id=contact_id, **{"from": source}) == "failed"
    assert await ws("undo", backup_id="unknown") == "failed"
    writes = [call for call in google.log if call[0] != "GET"]
    assert writes == []


async def test_saving_the_same_writes_nothing(hass, ws, google):
    contact_id = google.add("Erika Muster")
    assert await ws("save", contact_id=contact_id, changes={"given_name": "Erika"}) == {
        "contact_id": contact_id,
        "failed": [],
    }
    assert not [call for call in google.log if call[0] == "PATCH"]


async def test_changed_somewhere_else(hass, ws, google):
    contact_id = google.add("Erika Muster")
    await ws("suggestions")
    google.people[contact_id]["names"][0]["givenName"] = "Erica"
    google.touch(google.people[contact_id])
    answer = await ws(
        "save", contact_id=contact_id, seen="t0", changes={"given_name": "E"}
    )
    assert answer == "changed_meanwhile"
    assert await names(hass) == ["Erica Muster"]


async def test_contact_from_another_account(hass, ws, google):
    """What the page sends to take over a contact that only another account has."""
    saved = await ws(
        "save",
        changes={
            "given_name": "Erika",
            "family_name": "Muster",
            "company": "Beispiel",
            "birthday": "1980-02-03",
            "phones": [{"value": "0171 1234567", "type": "mobile"}],
            "emails": [{"value": "e@example.com", "type": ""}],
            "links": [{"value": "https://example.com", "type": ""}],
            "addresses": [
                {
                    "value": "Weg 1, 12345 Ort",
                    "street": "Weg 1",
                    "extended": "",
                    "postal_code": "12345",
                    "city": "Ort",
                    "country": "",
                    "type": "home",
                }
            ],
        },
    )
    [copy_] = google.people.values()
    assert copy_["resourceName"] == saved["contact_id"]
    assert copy_["addresses"][0]["city"] == "Ort"
    assert copy_["phoneNumbers"][0]["value"] == "0171 1234567"
    assert copy_["birthdays"][0]["date"]["year"] == 1980


async def test_backup_before_overwriting(hass, ws, google):
    contact_id = google.add("Stephanie Muster")
    changes = {"given_name": "Steffi"}
    await ws("save", contact_id=contact_id, changes=changes, backup=True)
    assert await names(hass) == ["Steffi Muster"]
    [undo] = (await ws("suggestions"))["undo"]
    assert (undo["action"], undo["names"]) == ("sync", ["Stephanie Muster"])
    await ws("undo", backup_id=undo["id"])
    assert await names(hass) == ["Stephanie Muster"]


async def test_first_name_replaces_the_second_one_too(ws, google):
    contact_id = google.add("Erika Muster")
    google.people[contact_id]["names"][0]["middleName"] = "Maria"
    google.touch(google.people[contact_id])
    await ws("save", contact_id=contact_id, changes={"given_name": "Erika"})
    name = google.people[contact_id]["names"][0]
    assert (name["givenName"], name.get("middleName")) == ("Erika", None)
