"""Application credentials for Google Contacts Sync."""

from homeassistant.components.application_credentials import AuthorizationServer
from homeassistant.core import HomeAssistant

from .const import OAUTH2_AUTHORIZE, OAUTH2_TOKEN


async def async_get_authorization_server(hass: HomeAssistant) -> AuthorizationServer:
    """Return Google's authorization server."""
    return AuthorizationServer(authorize_url=OAUTH2_AUTHORIZE, token_url=OAUTH2_TOKEN)


async def async_get_description_placeholders(hass: HomeAssistant) -> dict[str, str]:
    """Return the links shown in the credentials dialog."""
    return {
        "api_url": "https://console.cloud.google.com/apis/library/people.googleapis.com",
        "oauth_creds_url": "https://console.cloud.google.com/apis/credentials",
    }
