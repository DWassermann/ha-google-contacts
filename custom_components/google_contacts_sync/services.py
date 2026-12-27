"""Actions."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .websocket_api import async_all_contacts

SEARCH_SCHEMA = vol.Schema({vol.Optional("query", default=""): cv.string})


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the actions."""

    @callback
    def search(call: ServiceCall) -> ServiceResponse:
        words = call.data["query"].casefold().split()
        found = []
        for contact in async_all_contacts(hass):
            text = " ".join(
                [
                    contact["name"],
                    *contact["aliases"],
                    contact["company"],
                    *contact["labels"],
                    *(
                        v["value"]
                        for field in ("emails", "phones", "addresses")
                        for v in contact[field]
                    ),
                ]
            ).casefold()
            if all(word in text for word in words):
                found.append(contact)
        return {"contacts": found}

    hass.services.async_register(
        DOMAIN,
        "search",
        search,
        schema=SEARCH_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
