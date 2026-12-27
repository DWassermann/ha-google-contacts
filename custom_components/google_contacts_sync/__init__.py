"""Google Contacts Sync."""

from __future__ import annotations

from homeassistant.const import CONF_ACCESS_TOKEN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.config_entry_oauth2_flow import (
    OAuth2Session,
    async_get_config_entry_implementation,
)
from homeassistant.helpers.typing import ConfigType

from . import services, websocket_api
from .api import PeopleApi
from .const import DOMAIN
from .coordinator import ContactsConfigEntry, ContactsCoordinator, async_remove_store
from .geocode import DATA_GEOCODER, Geocoder

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up what all accounts share."""
    geocoder = hass.data[DATA_GEOCODER] = Geocoder(hass)
    await geocoder.async_load()
    services.async_register(hass)
    websocket_api.async_register(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ContactsConfigEntry) -> bool:
    """Set up one Google account."""
    session = OAuth2Session(
        hass, entry, await async_get_config_entry_implementation(hass, entry)
    )

    async def get_token() -> str:
        await session.async_ensure_token_valid()
        return session.token[CONF_ACCESS_TOKEN]

    coordinator = ContactsCoordinator(
        hass, entry, PeopleApi(async_get_clientsession(hass), get_token)
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    websocket_api.async_watch(hass, entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ContactsConfigEntry) -> bool:
    """Unload one Google account."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded and not [
        e
        for e in hass.config_entries.async_loaded_entries(DOMAIN)
        if e.entry_id != entry.entry_id
    ]:
        hass.data[DATA_GEOCODER].async_stop()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ContactsConfigEntry) -> None:
    """Delete the account's local copy."""
    await async_remove_store(hass, entry.entry_id)
