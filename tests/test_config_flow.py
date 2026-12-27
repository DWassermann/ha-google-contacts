"""Test the sign-in."""

import pytest

from homeassistant.helpers import config_entry_oauth2_flow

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
        (" ".join(OAUTH2_SCOPES), 200, "create_entry", None),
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


async def test_options(hass, aioclient_mock, make_entry):
    entry = make_entry()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"person": "person.jane", "geocode": True}
    )
    assert entry.options == {"person": "person.jane", "geocode": True}
