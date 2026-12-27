"""Test what people attach to bug reports."""

import json

from homeassistant.setup import async_setup_component

from custom_components.google_contacts_sync.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import CONNECTIONS, GROUPS, person


async def test_only_numbers(hass, aioclient_mock, make_entry):
    assert await async_setup_component(hass, "homeassistant", {})
    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(
        CONNECTIONS,
        json={
            "connections": [
                person(
                    1,
                    "Erika Muster",
                    phoneNumbers=[{"value": "0171 1234567"}],
                    emailAddresses=[{"value": "erika@example.com"}],
                ),
                person(2, "Max Muster"),
            ],
            "nextSyncToken": "private-sync-token",
        },
    )
    entry = make_entry(person="person.jane", geocode=False)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["contacts"] == 2
    assert result["with"]["phones"] == 1
    assert result["options"] == {"geocode": False, "person_chosen": True}
    text = json.dumps(result)
    for private in ("Erika", "0171", "example.com", "jane", "token", "people/"):
        assert private not in text
