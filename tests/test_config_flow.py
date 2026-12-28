"""Test the sign-in."""

import pytest
from homeassistant.components.application_credentials import (
    ClientCredential,
    async_import_client_credential,
)
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.google_contacts_sync.const import (
    DOMAIN,
    OAUTH2_SCOPES,
    OAUTH2_TOKEN,
    USERINFO_URL,
)

from .conftest import CONNECTIONS


@pytest.mark.parametrize(
    ("scope", "status", "result_type", "reason"),
    [
        (" ".join(OAUTH2_SCOPES), 200, "form", None),
        (" ".join(OAUTH2_SCOPES), 500, "abort", "cannot_connect"),
        ("openid email", 200, "abort", "missing_contacts_permission"),
        (" ".join(OAUTH2_SCOPES), 403, "abort", "api_disabled"),
    ],
)
@pytest.mark.usefixtures("current_request_with_host", "credentials")
async def test_flow(
    hass, hass_client_no_auth, aioclient_mock, scope, status, result_type, reason
):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert "auth%2Fcontacts" in result["url"] or "auth/contacts" in result["url"]
    state = config_entry_oauth2_flow._encode_jwt(
        hass,
        {
            "flow_id": result["flow_id"],
            "redirect_uri": "https://example.com/auth/external/callback",
        },
    )
    client = await hass_client_no_auth()
    assert (
        await client.get(f"/auth/external/callback?code=abcd&state={state}")
    ).status == 200
    aioclient_mock.post(
        OAUTH2_TOKEN,
        json={
            "access_token": "a",
            "refresh_token": "r",
            "expires_in": 3600,
            "scope": scope,
            "token_type": "Bearer",
        },
    )
    aioclient_mock.get(USERINFO_URL, json={"sub": "1", "email": "jane@example.com"})
    aioclient_mock.get(CONNECTIONS, status=status, json={})
    aioclient_mock.get("https://people.googleapis.com/v1/contactGroups", json={})
    result = await hass.config_entries.flow.async_configure(result["flow_id"])
    await hass.async_block_till_done()
    assert result["type"] == result_type
    assert result.get("reason") == reason
    if reason:
        return
    # Whose account is it? Then the page can show a name instead of an email address.
    assert result["step_id"] == "account"
    assert result["description_placeholders"] == {"account": "jane@example.com"}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {"person": "person.jane", "geocode": False, "address_search": True},
    )
    await hass.async_block_till_done()
    assert result["type"] == "create_entry"
    assert result["title"] == "jane@example.com"
    assert result["options"] == {
        "person": "person.jane",
        "geocode": False,
        "address_search": True,
    }


async def test_options(hass, aioclient_mock, make_entry):
    entry = make_entry()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"person": "person.jane", "geocode": True}
    )
    assert entry.options == {
        "person": "person.jane",
        "geocode": True,
        "address_search": False,
    }


@pytest.mark.usefixtures("current_request_with_host")
async def test_reuses_calendar_client(hass):
    assert await async_setup_component(hass, "application_credentials", {})
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert result["reason"] == "missing_credentials"
    for client, auth_domain in (
        ("unused", "google_old"),
        ("calendar-client", "google_new"),
    ):
        await async_import_client_credential(
            hass, "google", ClientCredential(client, "secret"), auth_domain
        )
    MockConfigEntry(
        domain="google", data={"auth_implementation": "google_new"}
    ).add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert result["type"] == "external"
    assert "client_id=calendar-client" in result["url"]


@pytest.mark.parametrize(
    ("sub", "reason"), [("jane", "reauth_successful"), ("eve", "wrong_account")]
)
@pytest.mark.usefixtures("current_request_with_host")
async def test_sign_in_again(
    hass, hass_client_no_auth, aioclient_mock, make_entry, sub, reason
):
    entry = make_entry("jane")
    aioclient_mock.get(CONNECTIONS, json={"nextSyncToken": "s"})
    aioclient_mock.get("https://people.googleapis.com/v1/contactGroups", json={})
    entry.async_start_reauth(hass)
    await hass.async_block_till_done()
    [flow] = hass.config_entries.flow.async_progress()
    result = await hass.config_entries.flow.async_configure(flow["flow_id"], {})
    state = config_entry_oauth2_flow._encode_jwt(
        hass,
        {
            "flow_id": result["flow_id"],
            "redirect_uri": "https://example.com/auth/external/callback",
        },
    )
    client = await hass_client_no_auth()
    await client.get(f"/auth/external/callback?code=abcd&state={state}")
    aioclient_mock.post(
        OAUTH2_TOKEN,
        json={
            "access_token": "new",
            "refresh_token": "r",
            "expires_in": 3600,
            "scope": " ".join(OAUTH2_SCOPES),
            "token_type": "Bearer",
        },
    )
    aioclient_mock.get(USERINFO_URL, json={"sub": sub, "email": "x@example.com"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"])
    await hass.async_block_till_done()
    assert result["reason"] == reason
    assert (entry.data["token"]["access_token"] == "new") is (sub == "jane")


async def test_description_placeholders(hass):
    from custom_components.google_contacts_sync.application_credentials import (
        async_get_description_placeholders,
    )

    links = await async_get_description_placeholders(hass)
    assert all(
        v.startswith("https://console.cloud.google.com/") for v in links.values()
    )
