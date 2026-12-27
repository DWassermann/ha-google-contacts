"""What people can attach to a bug report: counts, never contacts."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .const import CONF_GEOCODE, CONF_PERSON
from .coordinator import ContactsConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ContactsConfigEntry
) -> dict[str, Any]:
    """Return how one account is doing, without anything personal."""
    coordinator = entry.runtime_data
    contacts = list((coordinator.data or {}).values())
    return {
        "options": {
            "geocode": bool(entry.options.get(CONF_GEOCODE)),
            "person_chosen": bool(entry.options.get(CONF_PERSON)),
        },
        "last_update_success": coordinator.last_update_success,
        "last_error": type(coordinator.last_exception).__name__
        if coordinator.last_exception
        else None,
        "contacts": len(contacts),
        "labels": len(coordinator.labels),
        "with": {
            field: sum(bool(c[field]) for c in contacts)
            for field in (
                "own_photo",
                "birthday",
                "phones",
                "emails",
                "addresses",
                "links",
                "relations",
            )
        },
    }
