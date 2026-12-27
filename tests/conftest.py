"""Fixtures. All people here are made up."""

import time

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.components.application_credentials import (
    ClientCredential,
    async_import_client_credential,
)
from homeassistant.setup import async_setup_component

from custom_components.google_contacts_sync.const import DOMAIN, OAUTH2_SCOPES

CONNECTIONS = "https://people.googleapis.com/v1/people/me/connections"
GROUPS = "https://people.googleapis.com/v1/contactGroups"


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    """Load the integration from this repository."""


@pytest.fixture(autouse=True)
def _no_pause(monkeypatch):
    monkeypatch.setattr("custom_components.google_contacts_sync.geocode.PAUSE", 0)


@pytest.fixture
async def credentials(hass):
    assert await async_setup_component(hass, "application_credentials", {})
    await async_import_client_credential(
        hass, DOMAIN, ClientCredential("id", "secret"), "test"
    )


@pytest.fixture
def make_entry(hass, credentials):
    def make(name="jane", **options):
        entry = MockConfigEntry(
            domain=DOMAIN,
            title=f"{name}@example.com",
            unique_id=name,
            options=options,
            data={
                "auth_implementation": "test",
                "token": {
                    "access_token": f"token-{name}",
                    "refresh_token": "refresh",
                    "expires_at": time.time() + 3600,
                    "scope": " ".join(OAUTH2_SCOPES),
                },
            },
        )
        entry.add_to_hass(hass)
        return entry

    return make


def person(number, name, **fields):
    given, _, family = name.partition(" ")
    return {
        "resourceName": f"people/c{number}",
        "names": [{"displayName": name, "givenName": given, "familyName": family}],
        **fields,
    }
