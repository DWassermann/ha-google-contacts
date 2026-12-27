"""Keep contact photos the same in the accounts that allow it."""

from __future__ import annotations

import asyncio
import hashlib
import logging
from datetime import datetime
from typing import Any

from aiohttp import ClientError
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store
from homeassistant.util.hass_dict import HassKey

from .api import ApiError, PeopleApi
from .const import CONF_SYNC_PHOTOS, DOMAIN, SIGNAL_CHANGED, STORAGE_VERSION
from .contact import parse
from .coordinator import ContactsConfigEntry
from .matching import pair_key, same_people
from .writer import DATA_JOURNAL, Writer

_LOGGER = logging.getLogger(__name__)

COOLDOWN = 10
# Google limits how much an account may write per minute.
PAUSE = 2
RETRY = 3600

# ClientError: the sign-in could not be renewed.
_ERRORS = (ApiError, HomeAssistantError, ClientError)

DATA_PHOTOS: HassKey[PhotoSync] = HassKey(f"{DOMAIN}_photos")


def _hash(photo: bytes) -> str:
    return hashlib.sha256(photo).hexdigest()


class PhotoSync:
    """Copies photos between contacts of the same person.

    A missing photo is filled in once. Only a photo that was copied here is replaced later,
    when its counterpart is, so two photos that were different to begin with both stay.
    Removing one, or replacing both, ends this for the pair, so nothing comes back.
    """

    def __init__(self, hass: HomeAssistant) -> None:
        """Set up without anything copied."""
        self._hass = hass
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.photos", private=True
        )
        # Per pair: whether the photos are kept in step, and for each contact its account,
        # and the photo's address, hash and the hash of the one before.
        self._pairs: dict[str, dict[str, Any]] = {}
        self._retry: CALLBACK_TYPE | None = None
        self._debouncer = Debouncer(
            hass,
            _LOGGER,
            cooldown=COOLDOWN,
            immediate=False,
            function=self.async_run,
            background=True,
        )

    async def async_load(self) -> None:
        """Load what was copied and watch for changes."""
        self._pairs = await self._store.async_load() or {}
        async_dispatcher_connect(self._hass, SIGNAL_CHANGED, self._changed)
        self._hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, self._stop)

    @callback
    def _stop(self, _: Event) -> None:
        self._debouncer.async_shutdown()
        self._cancel_retry()

    @callback
    def _cancel_retry(self) -> None:
        if self._retry:
            self._retry()
            self._retry = None

    @callback
    def _changed(self) -> None:
        if len(self._entries()) > 1:
            self._debouncer.async_schedule_call()

    @callback
    def _entries(self) -> dict[str, ContactsConfigEntry]:
        """Return the accounts that allow it."""
        return {
            e.entry_id: e
            for e in self._hass.config_entries.async_loaded_entries(DOMAIN)
            if e.options.get(CONF_SYNC_PHOTOS)
        }

    async def async_forget(self, entry_id: str) -> None:
        """Forget a removed account."""
        self._pairs = {
            key: pair
            for key, pair in self._pairs.items()
            if all(side["entry_id"] != entry_id for side in pair["photos"].values())
        }
        await self._store.async_save(self._pairs)

    async def async_run(self) -> None:
        """Copy what is missing or was replaced."""
        contacts = [
            c for e in self._entries().values() for c in e.runtime_data.async_contacts()
        ]
        pairs = await self._hass.async_add_executor_job(
            same_people, contacts, set(self._hass.data[DATA_JOURNAL].dismissed)
        )
        failed = 0
        for pair in pairs:
            try:
                await self._async_pair(pair)
            except _ERRORS as err:
                failed += 1
                _LOGGER.debug("Photo not copied: %s", err)
        self._cancel_retry()
        if failed:
            _LOGGER.warning("%s photos could not be copied, trying again later", failed)
            self._retry = async_call_later(self._hass, RETRY, self._async_retry)

    @callback
    def _async_retry(self, _: datetime) -> None:
        self._retry = None
        self._changed()

    def _api(self, side: dict[str, str]) -> PeopleApi:
        entry = self._entries().get(side["entry_id"])
        if entry is None:
            raise HomeAssistantError("The account is no longer available")
        return entry.runtime_data.api

    def _local(self, side: dict[str, str]) -> str | None:
        entry = self._entries().get(side["entry_id"])
        contact = entry.runtime_data.data.get(side["contact_id"]) if entry else None
        if contact is None:
            raise HomeAssistantError("The contact is no longer available")
        return contact["photo"] if contact["own_photo"] else None

    async def _async_read(self, side: dict[str, str]) -> str | None:
        """Return the photo's address from Google, since the local copy can lag behind."""
        [person] = await self._api(side).async_get_people([side["contact_id"]])
        contact = parse(person)
        return contact["photo"] if contact["own_photo"] else None

    async def _async_pair(self, sides: list[dict[str, str]]) -> None:
        """Copy the photo of one contact to the other if it is missing or outdated there."""
        key = pair_key(*(s["contact_id"] for s in sides))
        local = [self._local(s) for s in sides]
        pair = self._pairs.get(key)
        if pair is None:
            if bool(local[0]) == bool(local[1]):
                return
            urls = [await self._async_read(s) for s in sides]
            if bool(urls[0]) != bool(urls[1]):
                await self._async_copy(key, sides, urls, 0 if urls[0] else 1)
            return
        photos = [pair["photos"][s["contact_id"]] for s in sides]
        if not pair["linked"] or local == [p["url"] for p in photos]:
            return

        urls = [await self._async_read(s) for s in sides]
        changed = []
        for i, (side, url, photo) in enumerate(zip(sides, urls, photos, strict=True)):
            if url is None or url == photo["url"]:
                continue
            new = _hash(await self._api(side).async_download_photo(url))
            if new in (photo["hash"], photo["old"]):
                # The same picture under a new address, or a late answer.
                photo["url"] = url
            else:
                changed.append(i)
        if None in urls or len(changed) == 2:
            pair["linked"] = False
        elif changed:
            await self._async_copy(key, sides, urls, changed[0])
            return
        await self._store.async_save(self._pairs)

    async def _async_copy(
        self, key: str, sides: list[dict[str, str]], urls: list[str | None], source: int
    ) -> None:
        """Copy the photo of one contact to the other, and remember both."""
        origin, target = sides[source], sides[1 - source]
        photo = await self._api(origin).async_download_photo(urls[source])
        self._api(target)
        entry = self._entries()[target["entry_id"]]
        await Writer(self._hass, entry).async_set_photo(target["contact_id"], photo)
        url = self._local(target)
        before = self._pairs.get(key, {}).get("photos", {})
        self._pairs[key] = {
            "linked": True,
            "photos": {
                side["contact_id"]: {
                    "entry_id": side["entry_id"],
                    "url": address,
                    "hash": digest,
                    "old": before.get(side["contact_id"], {}).get("hash"),
                }
                for side, address, digest in (
                    (origin, urls[source], _hash(photo)),
                    # Google compresses it again, so the copy has its own hash.
                    (target, url, await self._async_hash(target, url)),
                )
            },
        }
        await self._store.async_save(self._pairs)
        await asyncio.sleep(PAUSE)

    async def _async_hash(self, side: dict[str, str], url: str | None) -> str | None:
        try:
            return (
                _hash(await self._api(side).async_download_photo(url)) if url else None
            )
        except _ERRORS:
            return None
