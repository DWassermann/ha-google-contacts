"""Look up addresses at OpenStreetMap, slowly and only once each."""

from __future__ import annotations

import asyncio
import logging
import re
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
# The policy also asks for a way to reach whoever wrote the application.
USER_AGENT = "HomeAssistant-GoogleContactsSync (+https://github.com/DWassermann/ha-google-contacts)"
# Nominatim's usage policy allows at most one request per second.
PAUSE = 1.5
# An address that was not found is tried again after this many days.
RETRY_DAYS = 30
# Raise this when the queries get better, so that addresses not found so far are tried again.
QUERIES_VERSION = 3
SAVE_DELAY = 30
# Any address can be looked up, so forget the oldest ones.
MAX_PLACES = 10_000
SIGNAL_GEOCODED = f"{DOMAIN}_geocoded"

DATA_GEOCODER: HassKey[Geocoder] = HassKey(f"{DOMAIN}_geocoder")


_COUNTRIES = {"de": "Deutschland", "germany": "Deutschland"}


def queries(address: str) -> list[dict[str, str]]:
    """Return the searches to try for an address, the most exact one first.

    People and phones write "9 Example Street, Town 12345", which Nominatim reads badly for
    German addresses, and misspell towns that the postcode already identifies.
    """
    parts = [p.strip() for p in address.split(",") if p.strip()]
    # "Example Street, 9" is one part.
    if len(parts) > 1 and re.fullmatch(r"\d+\s?[a-zA-Z]?", parts[1]):
        parts[:2] = [f"{parts[0]} {parts[1]}"]
    parts = [
        re.sub(
            r"(?i)(?<=\w)pl\.(?=\s|$)",
            "platz",
            re.sub(r"(?i)(?<=\w)str\.(?=\s|\d|$)", "straße", p),
        )
        for p in parts
    ]
    parts = [_COUNTRIES.get(p.casefold(), p) for p in parts]
    if (match := re.fullmatch(r"(\d+\s?[a-zA-Z]?)\s+(\D.*)", parts[0])) and not (
        re.fullmatch(r"\d{5}", match[1])
    ):
        parts[0] = f"{match[2]} {match[1]}"
    parts = [re.sub(r"^(\D.*?)\s+(\d{5})$", r"\2 \1", p) for p in parts]
    tidy = ", ".join(parts)
    result = [{"q": tidy}]
    if tidy != address:
        result.append({"q": address})
    # "Café Example, Example Street 9, 12345 Town": a venue in front hides the address.
    if len(parts) > 2 and not re.search(r"\d", parts[0]) and re.search(r"\d", parts[1]):
        parts = parts[1:]
        result.append({"q": ", ".join(parts)})
    postcode = next((m[0] for p in parts[1:] if (m := re.match(r"\d{5}\b", p))), None)
    if postcode:
        result.append({"street": parts[0], "postalcode": postcode})
    return result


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
        self._lock = asyncio.Lock()

    async def async_load(self) -> None:
        """Load the cache."""
        self._places = await self._store.async_load() or {}

    def get(self, address: str) -> tuple[float, float] | None:
        """Return the known position of an address."""
        place = self._places.get(address, {})
        return (place["lat"], place["lon"]) if "lat" in place else None

    def is_unknown(self, address: str) -> bool:
        """Return whether an address was looked up without success."""
        return "lat" not in self._places.get(address, {"lat": 0})

    @callback
    def async_queue(self, addresses: Iterable[str]) -> None:
        """Look up every address that is not known yet."""
        for address in addresses:
            if self._is_due(address):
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
                found = found or position is not None
                self._remember(address, position)
        finally:
            self._cancel = None
            if found:
                async_dispatcher_send(self.hass, SIGNAL_GEOCODED)

    @callback
    def _remember(self, address: str, position: tuple[float, float] | None) -> None:
        place: dict[str, Any] = {
            "tried": dt_util.utcnow().toordinal(),
            "version": QUERIES_VERSION,
        }
        if position:
            place |= {"lat": position[0], "lon": position[1]}
        self._places.pop(address, None)
        self._places[address] = place
        while len(self._places) > MAX_PLACES:
            del self._places[next(iter(self._places))]
        self._store.async_delay_save(lambda: self._places, SAVE_DELAY)

    async def async_locate(self, address: str) -> tuple[float, float] | None:
        """Return an address's position now, from the cache if possible."""
        if not self._is_due(address):
            return self.get(address)
        position = await self._lookup(address)
        self._remember(address, position)
        return position

    def _is_due(self, address: str) -> bool:
        place = self._places.get(address)
        return place is None or (
            "lat" not in place
            and (
                dt_util.utcnow().toordinal() - place["tried"] >= RETRY_DAYS
                or place.get("version", 1) < QUERIES_VERSION
            )
        )

    async def _lookup(self, address: str) -> tuple[float, float] | None:
        async with self._lock:
            try:
                return await self._request(address)
            finally:
                await asyncio.sleep(PAUSE)

    async def _request(self, address: str) -> tuple[float, float] | None:
        for number, query in enumerate(queries(address)):
            if number:
                await asyncio.sleep(PAUSE)
            async with asyncio.timeout(20):
                async with async_get_clientsession(self.hass).get(
                    URL,
                    params=query | {"format": "jsonv2", "limit": "1"},
                    headers={"User-Agent": USER_AGENT},
                ) as resp:
                    resp.raise_for_status()
                    result = await resp.json()
            if result:
                return (
                    round(float(result[0]["lat"]), 6),
                    round(float(result[0]["lon"]), 6),
                )
        return None
