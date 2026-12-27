"""Give dashboard cards the contacts, and tell them about changes."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)

from .const import DOMAIN
from .coordinator import ContactsConfigEntry
from .geocode import SIGNAL_GEOCODED

SIGNAL_CHANGED = f"{DOMAIN}_changed"


@callback
def async_all_contacts(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return the contacts of every loaded account."""
    entries: list[ContactsConfigEntry] = hass.config_entries.async_loaded_entries(
        DOMAIN
    )
    return [c for e in entries for c in e.runtime_data.async_contacts()]


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the command."""
    websocket_api.async_register_command(hass, ws_subscribe)


@callback
def async_watch(hass: HomeAssistant, entry: ContactsConfigEntry) -> None:
    """Announce this account's changes."""

    @callback
    def changed() -> None:
        async_dispatcher_send(hass, SIGNAL_CHANGED)

    entry.async_on_unload(entry.runtime_data.async_add_listener(changed))

    @callback
    def state_changed() -> None:
        changed()
        if entry.state is ConfigEntryState.NOT_LOADED:
            unsubscribe()

    unsubscribe = entry.async_on_state_change(state_changed)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send all contacts now, and again after every change."""
    last: list[dict[str, Any]] | None = None

    @callback
    def send() -> None:
        nonlocal last
        if (contacts := async_all_contacts(hass)) != last:
            last = contacts
            connection.send_event(msg["id"], {"contacts": contacts})

    unsubscribe = [
        async_dispatcher_connect(hass, signal, send)
        for signal in (SIGNAL_CHANGED, SIGNAL_GEOCODED)
    ]

    @callback
    def stop() -> None:
        for unsub in unsubscribe:
            unsub()

    connection.subscriptions[msg["id"]] = stop
    connection.send_result(msg["id"])
    send()
