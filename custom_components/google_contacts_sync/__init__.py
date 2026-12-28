"""Google Contacts Sync."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import CONF_ACCESS_TOKEN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.config_entry_oauth2_flow import (
    OAuth2Session,
    async_get_config_entry_implementation,
)
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from . import services, websocket_api
from .addresses import DATA_SEARCH, AddressSearch
from .api import PeopleApi
from .const import DOMAIN
from .coordinator import ContactsConfigEntry, ContactsCoordinator, async_remove_store
from .geocode import DATA_GEOCODER, Geocoder
from .photos import DATA_PHOTOS, PhotoLog
from .writer import DATA_JOURNAL, Journal

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up what all accounts share."""
    geocoder = hass.data[DATA_GEOCODER] = Geocoder(hass)
    await geocoder.async_load()
    services.async_register(hass)
    websocket_api.async_register(hass)
    journal = hass.data[DATA_JOURNAL] = Journal(hass)
    await journal.async_load()
    hass.data[DATA_SEARCH] = AddressSearch(hass)
    photos = hass.data[DATA_PHOTOS] = PhotoLog(hass)
    await photos.async_load()
    await _async_register_panel(hass)
    return True


async def _async_register_panel(hass: HomeAssistant) -> None:
    """Add the contacts page to the sidebar."""
    integration = await async_get_integration(hass, DOMAIN)
    url = f"/{DOMAIN}/panel.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(url, str(Path(__file__).parent / "panel.js"), False)]
    )
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path="contacts",
        webcomponent_name="google-contacts-sync-panel",
        sidebar_title="Kontakte" if hass.config.language == "de" else "Contacts",
        sidebar_icon="mdi:account-box-multiple",
        module_url=f"{url}?v={integration.version}",
    )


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
    if journal := hass.data.get(DATA_JOURNAL):
        await journal.async_forget(entry.entry_id)
    if photos := hass.data.get(DATA_PHOTOS):
        await photos.async_forget(entry.entry_id)
