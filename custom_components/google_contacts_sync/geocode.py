"""Look up addresses at OpenStreetMap, slowly and only once each."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Iterable
from typing import Any

from aiohttp import ClientError
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN, STORAGE_VERSION

_LOGGER = logging.getLogger(__name__)

URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "HomeAssistant-GoogleContactsSync/0.1"
# Nominatim's usage policy allows at most one request per second.
PAUSE = 1.5
# An address that was not found is tried again after this many days.
RETRY_DAYS = 30
SAVE_DELAY = 30
SIGNAL_GEOCODED = f"{DOMAIN}_geocoded"

DATA_GEOCODER: HassKey[Geocoder] = HassKey(f"{DOMAIN}_geocoder")


class Geocoder:
    """One queue and one cache for all accounts."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Set up the empty cache."""
        self.hass = hass
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.places", private=True
        )
        self._places: dict[str, dict[str, Any]] = {}
        self._queue: dict[str, None] = {}
        self._cancel: CALLBACK_TYPE | None = None

    async def async_load(self) -> None:
        """Load the cache."""
        self._places = await self._store.async_load() or {}

    def get(self, address: str) -> tuple[float, float] | None:
        """Return the known position of an address."""
        place = self._places.get(address, {})
        return (place["lat"], place["lon"]) if "lat" in place else None

    @callback
    def async_queue(self, addresses: Iterable[str]) -> None:
        """Look up every address that is not known yet."""
        today = dt_util.utcnow().toordinal()
        for address in addresses:
            place = self._places.get(address)
            if place is None or (
                "lat" not in place and today - place["tried"] >= RETRY_DAYS
            ):
                self._queue[address] = None
        if self._queue and self._cancel is None:
            task = self.hass.async_create_background_task(
                self._run(), f"{DOMAIN} geocoding"
            )
            self._cancel = task.cancel

    @callback
    def async_stop(self) -> None:
        """Stop looking up addresses."""
        self._queue.clear()
        if self._cancel:
            self._cancel()

    async def _run(self) -> None:
        found = False
        try:
            while self._queue:
                address = next(iter(self._queue))
                try:
                    position = await self._lookup(address)
                except (ClientError, TimeoutError, ValueError, KeyError) as err:
                    # Not the address's fault: leave the rest for the next update.
                    _LOGGER.debug("Address lookup failed: %s", type(err).__name__)
                    self._queue.clear()
                    break
                self._queue.pop(address, None)
                place: dict[str, Any] = {"tried": dt_util.utcnow().toordinal()}
                if position:
                    place |= {"lat": position[0], "lon": position[1]}
                    found = True
                self._places[address] = place
                self._store.async_delay_save(lambda: self._places, SAVE_DELAY)
                await asyncio.sleep(PAUSE)
        finally:
            self._cancel = None
            if found:
                async_dispatcher_send(self.hass, SIGNAL_GEOCODED)

    async def _lookup(self, address: str) -> tuple[float, float] | None:
        async with asyncio.timeout(20):
            async with async_get_clientsession(self.hass).get(
                URL,
                params={"q": address, "format": "jsonv2", "limit": "1"},
                headers={"User-Agent": USER_AGENT},
            ) as resp:
                resp.raise_for_status()
                result = await resp.json()
        if not result:
            return None
        return round(float(result[0]["lat"]), 6), round(float(result[0]["lon"]), 6)
