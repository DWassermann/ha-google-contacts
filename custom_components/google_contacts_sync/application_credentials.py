"""Application credentials for Google Contacts Sync."""

from homeassistant.components.application_credentials import (
    DATA_COMPONENT,
    AuthorizationServer,
    async_import_client_credential,
)
from homeassistant.core import HomeAssistant

from .const import DOMAIN, OAUTH2_AUTHORIZE, OAUTH2_TOKEN

CALENDAR_DOMAIN = "google"


async def async_get_authorization_server(hass: HomeAssistant) -> AuthorizationServer:
    """Return Google's authorization server."""
    return AuthorizationServer(authorize_url=OAUTH2_AUTHORIZE, token_url=OAUTH2_TOKEN)


async def async_get_description_placeholders(hass: HomeAssistant) -> dict[str, str]:
    """Return the links shown in the credentials dialog."""
    return {
        "api_url": "https://console.cloud.google.com/apis/library/people.googleapis.com",
        "oauth_creds_url": "https://console.cloud.google.com/apis/credentials",
    }


async def async_reuse_calendar_credentials(hass: HomeAssistant) -> None:
    """Use the Google Calendar integration's OAuth client if this one has none.

    Only the client that a calendar entry is signed in with counts, so leftovers from failed
    attempts are ignored. It is copied within Home Assistant's own credentials storage.
    """
    storage = hass.data[DATA_COMPONENT]
    if storage.async_client_credentials(DOMAIN):
        return
    clients = storage.async_client_credentials(CALENDAR_DOMAIN)
    for entry in hass.config_entries.async_entries(CALENDAR_DOMAIN):
        if client := clients.get(entry.data.get("auth_implementation", "")):
            await async_import_client_credential(hass, DOMAIN, client)
            return
