"""Suggest addresses while typing, and write the ones people have in one way."""

from __future__ import annotations

import asyncio
import hashlib
import re
from collections import defaultdict
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN
from .contact import compose
from .geocode import USER_AGENT

# Nominatim forbids searching while typing. Photon has the same data and is made for it.
URL = "https://photon.komoot.io/api/"
# Photon asks for fair use: at most one request per second for everyone in this home.
PAUSE = 1.0
MAX_CACHED = 500
MAX_RESULTS = 5
# Addresses completed online in one go.
MAX_ONLINE = 25

DATA_SEARCH: HassKey[AddressSearch] = HassKey(f"{DOMAIN}_address_search")

type Parts = dict[str, str]

_SMALL_WORDS = {
    *("am", "an", "auf", "bei", "beim", "dem", "den", "der", "die", "im", "in"),
    *("ob", "of", "the", "und", "unter", "vom", "von", "vor", "zu", "zum", "zur"),
}


def _case(text: str) -> str:
    """Return "Bad Town" for "bad town" and "BAD TOWN". Anything mixed is on purpose."""
    if not (text.islower() or (text.isupper() and len(text) > 3)):
        return text
    words = re.split(r"([\s-]+)", text.lower())
    return "".join(
        w if i and w in _SMALL_WORDS else w[:1].upper() + w[1:]
        for i, w in enumerate(words)
    )


def tidy(address: dict[str, Any], country: str | None) -> Parts:
    """Return an address's parts, spelled the usual way."""
    parts = {
        key: " ".join(address[key].split()).strip(" ,")
        for key in ("street", "extended", "postal_code", "city", "country")
    }
    street = parts["street"]
    where = parts["country"].casefold() or (country or "").casefold()
    if where in {"de", "at", "ch", "deutschland", "germany", "österreich", "schweiz"}:
        long = "strasse" if where in {"ch", "schweiz"} else "straße"
        street = re.sub(
            r"(?<=[a-zäöüß])str(?:\.|(?=\s*\d|$))\s*(?=\S|$)", f"{long} ", street
        )
        street = re.sub(r"\bStr(?:\.|(?=\s*\d|$))\s*", f"{long.capitalize()} ", street)
        street = re.sub(r"(?<=[a-zäöüß])pl\.\s*", "platz ", street)
        if long == "straße":
            street = re.sub(r"(?<=[Ss])trasse\b", "traße", street)
        # "Example Street5" and "5 A"
        street = re.sub(r"(?<=[a-zäöüß]{3})(?=\d+\s?[a-zA-Z]?$)", " ", street)
        street = re.sub(
            r"(?<=\d)\s*([a-zA-Z])$", lambda m: m[1].lower(), street.strip()
        )
    parts["street"] = _case(" ".join(street.split()))
    parts["city"] = _case(parts["city"])
    return parts


def _key(text: str) -> str:
    text = text.casefold().replace("strasse", "str").replace("str.", "str")
    return re.sub(r"[^\w]", "", text)


def _is_incomplete(parts: Parts) -> bool:
    """Return whether the postcode or the town is missing, but could be found."""
    return bool(re.search(r"\D\s*\d", parts["street"])) and (
        bool(parts["postal_code"]) != bool(parts["city"])
    )


def _fill(parts: Parts, candidates: list[Parts]) -> Parts | None:
    """Return the address with what is missing, if there is only one possibility."""
    found = {
        (c["postal_code"], c["city"])
        for c in candidates
        if c["postal_code"]
        and c["city"]
        and _key(c["street"]) == _key(parts["street"])
        and (
            c["postal_code"] == parts["postal_code"]
            if parts["postal_code"]
            else _key(c["city"]) == _key(parts["city"])
        )
    }
    if len(found) != 1:
        return None
    [(postal_code, city)] = found
    return parts | {"postal_code": postal_code, "city": city}


def ignore_key(contact_id: str, value: str) -> str:
    """Return the key under which an address is left as it is."""
    digest = hashlib.sha256(value.encode()).hexdigest()[:16]
    return f"adr:{contact_id}:{digest}"


def _proposal(contact: dict[str, Any], address: dict[str, Any], to: Parts) -> dict:
    return {
        "contact_id": contact["id"],
        "seen": contact["updated"],
        "original": address["value"],
        "text": compose(to),
        "key": ignore_key(contact["id"], address["value"]),
        **{k: to[k] for k in ("street", "postal_code", "city")},
    }


def proposals(
    contacts: list[dict[str, Any]],
    everything: list[dict[str, Any]],
    country: str | None,
    ignored: set[str],
) -> tuple[list[dict[str, Any]], list[tuple[dict[str, Any], dict[str, Any], Parts]]]:
    """Return addresses to write differently, and those that are still incomplete."""
    known: defaultdict[str, list[Parts]] = defaultdict(list)
    for contact in everything:
        for address in contact["addresses"]:
            parts = tidy(address, country)
            known[_key(parts["street"])].append(parts)

    result, incomplete = [], []
    for contact in contacts:
        for address in contact["addresses"]:
            if ignore_key(contact["id"], address["value"]) in ignored:
                continue
            to = tidy(address, country)
            if not to["street"] and not to["city"]:
                continue
            if _is_incomplete(to):
                if filled := _fill(to, known[_key(to["street"])]):
                    to = filled
                else:
                    incomplete.append((contact, address, to))
            changed = any(
                to[k] != address[k] for k in ("street", "postal_code", "city")
            )
            # Google has it as one text only, or with the parts in an odd order.
            loose = address["loose"] and compose(to) != address["value"]
            if changed or loose:
                result.append(_proposal(contact, address, to))
    return result, incomplete


def _parse(
    feature: dict[str, Any], query: str, home: str | None
) -> dict[str, Any] | None:
    """Return a search result as an address."""
    found = feature["properties"]
    is_street = found.get("type") == "street"
    street = found.get("street") or (found.get("name") if is_street else None)
    city = found.get("city") or found.get("locality") or found.get("district")
    if not street or not city:
        return None
    number = found.get("housenumber")
    if not number and is_street:
        # OpenStreetMap doesn't know every house, so take the number as typed.
        typed = re.search(r"(?:^|\s)(\d{1,4}\s?[a-zA-Z]?)\b(?!\d)", query)
        number = typed[1].strip() if typed else None
    code = (found.get("countrycode") or "").upper()
    if number:
        first = code in {"US", "CA", "GB", "IE", "AU", "NZ", "FR"}
        street = f"{number} {street}" if first else f"{street} {number}"
    return {
        "street": street,
        "postal_code": found.get("postcode") or "",
        "city": city,
        "country": found.get("country") or "",
        "abroad": bool(home) and code != home,
    }


class AddressSearch:
    """Searches at Photon, slowly, and remembers the answers until a restart."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Set up without any answers."""
        self._hass = hass
        self._cache: dict[str, list[dict[str, Any]]] = {}
        self._latest: dict[str, str] = {}
        self._lock = asyncio.Lock()

    async def async_search(
        self, query: str, asker: str | None = None
    ) -> list[dict[str, Any]]:
        """Return addresses for a text. Only an asker's latest question is answered."""
        query = " ".join(query.split())
        key = query.casefold()
        if asker:
            self._latest[asker] = key
        if key not in self._cache:
            async with self._lock:
                if asker and self._latest.get(asker) != key:
                    return []
                if key not in self._cache:
                    try:
                        self._cache[key] = await self._request(query)
                    finally:
                        await asyncio.sleep(PAUSE)
                    while len(self._cache) > MAX_CACHED:
                        del self._cache[next(iter(self._cache))]
        return self._cache.get(key, [])

    async def _request(self, query: str) -> list[dict[str, Any]]:
        config = self._hass.config
        params = [
            ("q", query),
            ("limit", "12"),
            ("lang", "default"),
            # About 10 km around: enough to list nearby places first.
            ("lat", str(round(config.latitude, 1))),
            ("lon", str(round(config.longitude, 1))),
            ("layer", "house"),
            ("layer", "street"),
        ]
        async with asyncio.timeout(10):
            async with async_get_clientsession(self._hass).get(
                URL, params=params, headers={"User-Agent": USER_AGENT}
            ) as resp:
                resp.raise_for_status()
                answer = await resp.json()
        result: list[dict[str, Any]] = []
        for feature in answer["features"]:
            address = _parse(feature, query, config.country)
            if address and address not in result:
                result.append(address)
        return result[:MAX_RESULTS]

    async def async_complete(
        self, incomplete: list[tuple[dict[str, Any], dict[str, Any], Parts]]
    ) -> list[dict[str, Any]]:
        """Return proposals for addresses whose postcode or town could be found."""
        result = []
        for contact, address, parts in incomplete[:MAX_ONLINE]:
            town = parts["postal_code"] or parts["city"]
            found = await self.async_search(f"{parts['street']}, {town}")
            if filled := _fill(parts, found):
                result.append(_proposal(contact, address, filled))
        return result
