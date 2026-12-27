"""Test reading, updating and exposing contacts."""

from datetime import timedelta

import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

from custom_components.google_contacts_sync.const import DOMAIN

from .conftest import CONNECTIONS, GROUPS, person

LABELS = {
    "contactGroups": [
        {
            "resourceName": "contactGroups/f",
            "name": "Friends",
            "groupType": "USER_CONTACT_GROUP",
        },
        {
            "resourceName": "contactGroups/myContacts",
            "name": "myContacts",
            "groupType": "SYSTEM_CONTACT_GROUP",
        },
    ]
}
MEMBER = [
    {"contactGroupMembership": {"contactGroupResourceName": f"contactGroups/{g}"}}
    for g in ("f", "myContacts")
]


async def setup(hass, entry):
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def later(hass, minutes=6):
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=minutes))
    await hass.async_block_till_done(wait_background_tasks=True)


async def search(hass, query=""):
    result = await hass.services.async_call(
        DOMAIN, "search", {"query": query}, blocking=True, return_response=True
    )
    return result["contacts"]


async def test_changes(hass, aioclient_mock, make_entry):
    aioclient_mock.get(GROUPS, json=LABELS)
    aioclient_mock.get(
        CONNECTIONS,
        json={
            "connections": [
                person(1, "Zoe A", memberships=MEMBER),
                person(2, "ben B"),
                person(3, "Old C"),
            ],
            "nextSyncToken": "s1",
        },
    )
    entry = make_entry(person="person.jane")
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    found = await search(hass)
    assert [c["name"] for c in found] == ["ben B", "Old C", "Zoe A"]
    assert found[2]["labels"] == ["Friends"]
    assert found[0]["source"] == {
        "entry_id": entry.entry_id,
        "account": "jane@example.com",
        "person": "person.jane",
    }
    assert hass.states.get("sensor.jane_example_com_contacts").state == "3"

    aioclient_mock.clear_requests()
    aioclient_mock.get(
        CONNECTIONS,
        json={
            "connections": [
                person(1, "Zoe New"),
                {"resourceName": "people/c2", "metadata": {"deleted": True}},
                person(
                    4, "Merged C", metadata={"previousResourceNames": ["people/c3"]}
                ),
            ],
            "nextSyncToken": "s2",
        },
    )
    await later(hass)
    assert aioclient_mock.mock_calls[0][1].query["syncToken"] == "s1"
    assert [c["name"] for c in await search(hass)] == ["Merged C", "Zoe New"]


async def test_pages_and_expired_token(hass, aioclient_mock, make_entry):
    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(
        f"{CONNECTIONS}",
        json={"connections": [person(1, "One A")], "nextSyncToken": "s1"},
    )
    await setup(hass, make_entry())
    aioclient_mock.clear_requests()

    full = {"personFields": None}
    from custom_components.google_contacts_sync.api import PERSON_FIELDS

    base = {
        "personFields": PERSON_FIELDS,
        "pageSize": "1000",
        "requestSyncToken": "true",
    }
    aioclient_mock.get(
        CONNECTIONS,
        params=base | {"syncToken": "s1"},
        status=400,
        json={"error": {"message": "x", "details": [{"reason": "EXPIRED_SYNC_TOKEN"}]}},
    )
    aioclient_mock.get(
        CONNECTIONS,
        params=base | {"pageToken": "p2"},
        json={"connections": [person(6, "Six B")], "nextSyncToken": "s9"},
    )
    aioclient_mock.get(
        CONNECTIONS,
        params=base,
        json={"connections": [person(5, "Five A")], "nextPageToken": "p2"},
    )
    await later(hass)
    assert [c["name"] for c in await search(hass)] == ["Five A", "Six B"]


async def test_outage_keeps_contacts(hass, aioclient_mock, make_entry):
    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(
        CONNECTIONS, json={"connections": [person(1, "One A")], "nextSyncToken": "s1"}
    )
    await setup(hass, make_entry())
    aioclient_mock.clear_requests()
    aioclient_mock.get(CONNECTIONS, status=503, text="busy")
    await later(hass)
    assert len(await search(hass)) == 1


async def test_reauth(hass, aioclient_mock, make_entry):
    aioclient_mock.get(CONNECTIONS, status=401, json={"error": {"message": "no"}})
    entry = make_entry()
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert hass.config_entries.flow.async_progress()[0]["step_id"] == "reauth_confirm"


async def test_two_accounts_subscribe_geocode(
    hass, aioclient_mock, hass_ws_client, make_entry
):
    aioclient_mock.get(GROUPS, json={})
    home = [{"formattedValue": "Musterweg 1\nMusterstadt"}]
    aioclient_mock.get(
        CONNECTIONS,
        json={
            "connections": [person(1, "Same Person", addresses=home)],
            "nextSyncToken": "s",
        },
    )
    aioclient_mock.get(
        "https://nominatim.openstreetmap.org/search",
        json=[{"lat": "48.1", "lon": "10.2"}],
    )
    first, second = make_entry("jane", geocode=True), make_entry("joe")
    await setup(hass, first)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe"})
    assert (await client.receive_json())["success"]
    contacts = (await client.receive_json())["event"]["contacts"]
    assert {c["source"]["account"] for c in contacts} == {
        "jane@example.com",
        "joe@example.com",
    }
    await hass.async_block_till_done(wait_background_tasks=True)
    by_account = {c["source"]["account"]: c["addresses"][0] for c in await search(hass)}
    assert by_account["jane@example.com"]["latitude"] == 48.1
    assert "latitude" not in by_account["joe@example.com"]
    lookups = [c for c in aioclient_mock.mock_calls if "nominatim" in str(c[1])]
    assert len(lookups) == 1
    assert await hass.config_entries.async_remove(second.entry_id)
    await hass.async_block_till_done()
    assert len(await search(hass)) == 1


async def test_copy_survives_restart(hass, hass_storage, aioclient_mock, make_entry):
    entry = make_entry()
    from custom_components.google_contacts_sync.api import PERSON_FIELDS
    from custom_components.google_contacts_sync.contact import parse

    hass_storage[f"{DOMAIN}.{entry.entry_id}"] = {
        "version": 1,
        "key": f"{DOMAIN}.{entry.entry_id}",
        "data": {
            "fields": PERSON_FIELDS,
            "sync_token": "old",
            "labels": {},
            "contacts": {"people/c1": parse(person(1, "Kept A"))},
        },
    }
    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(CONNECTIONS, json={"nextSyncToken": "s2"})
    await setup(hass, entry)
    assert aioclient_mock.mock_calls[0][1].query["syncToken"] == "old"
    assert [c["name"] for c in await search(hass)] == ["Kept A"]


async def test_unload_and_token_problems(hass, aioclient_mock, make_entry, monkeypatch):
    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(
        CONNECTIONS, json={"connections": [person(1, "One A")], "nextSyncToken": "s"}
    )
    entry = make_entry()
    await setup(hass, entry)
    for _ in range(3):
        assert await hass.config_entries.async_reload(entry.entry_id)
    assert len(entry._on_state_change) == 1
    # Google revokes the refresh token: sign in again.
    hass.config_entries.async_update_entry(
        entry, data=entry.data | {"token": entry.data["token"] | {"expires_at": 0}}
    )
    aioclient_mock.post(
        "https://oauth2.googleapis.com/token",
        status=400,
        json={"error": "invalid_grant"},
    )
    await later(hass)
    assert len(await search(hass)) == 1
    assert [f["step_id"] for f in hass.config_entries.flow.async_progress()] == [
        "reauth_confirm"
    ]
