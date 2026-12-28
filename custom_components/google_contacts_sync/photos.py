"""Know which of two photos of the same person is newer.

Google doesn't say when a photo was set, so this notes when a new one is first seen.
"""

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
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.hass_dict import HassKey

from .api import ApiError
from .const import DOMAIN, SIGNAL_CHANGED, STORAGE_VERSION
from .coordinator import ContactsConfigEntry
from .matching import in_several_accounts
from .writer import DATA_JOURNAL, Writer

_LOGGER = logging.getLogger(__name__)

COOLDOWN = 2
RETRY = 900
# Photos remembered per contact, to recognize an old one in a late answer.
MAX_SEEN = 5
# The time of photos that were there from the start: nobody knows which one is newer.
UNKNOWN = 0.0

DATA_PHOTOS: HassKey[PhotoLog] = HassKey(f"{DOMAIN}_photos")

# ClientError: the sign-in could not be renewed.
_ERRORS = (ApiError, HomeAssistantError, ClientError)


class PhotoLog:
    """When the photos of people in several accounts were first seen."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Set up the empty log."""
        self._hass = hass
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.photos", private=True
        )
        # Per contact: the account, and address, hash and time of its photos, latest first.
        self._log: dict[str, dict[str, Any]] = {}
        self._lock = asyncio.Lock()
        self._retry: CALLBACK_TYPE | None = None
        self._debouncer = Debouncer(
            hass,
            _LOGGER,
            cooldown=COOLDOWN,
            immediate=False,
            function=self.async_run,
            background=True,
        )
        # Goes up whenever a time was noted, so that pages ask for suggestions again.
        self.revision = 0

    async def async_load(self) -> None:
        """Load the log and watch for changes."""
        self._log = await self._store.async_load() or {}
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
        if self._log or len(self._entries()) > 1:
            self._debouncer.async_schedule_call()

    @callback
    def _entries(self) -> dict[str, ContactsConfigEntry]:
        return {
            e.entry_id: e
            for e in self._hass.config_entries.async_loaded_entries(DOMAIN)
        }

    async def async_forget(self, entry_id: str) -> None:
        """Forget a removed account."""
        self._log = {k: v for k, v in self._log.items() if v["entry_id"] != entry_id}
        await self._store.async_save(self._log)

    @callback
    def time(self, contact: dict[str, Any]) -> float | None:
        """Return when the contact's photo was first seen, or None if not looked at yet."""
        for seen in self._log.get(contact["id"], {}).get("seen", []):
            if seen["url"] == contact["photo"]:
                return seen["time"]
        return None

    @callback
    def photo_id(self, contact: dict[str, Any]) -> str | None:
        """Return what identifies the picture, which a copy shares with its original."""
        for seen in self._log.get(contact["id"], {}).get("seen", []):
            if seen["url"] == contact["photo"]:
                return seen.get("copy_of") or seen["hash"]
        return None

    async def async_run(self) -> None:
        """Note new photos."""
        entries = self._entries()
        contacts = [
            c for e in entries.values() for c in e.runtime_data.async_contacts()
        ]
        several = await self._hass.async_add_executor_job(
            in_several_accounts, contacts, set(self._hass.data[DATA_JOURNAL].linked)
        )
        ids = {c["id"]: c["source"]["entry_id"] for c in contacts}
        gone = [
            contact_id
            for contact_id, log in self._log.items()
            if log["entry_id"] in entries and contact_id not in ids
        ]
        for contact_id in gone:
            del self._log[contact_id]

        now = dt_util.utcnow().timestamp()
        changed = failed = 0
        for contact_id, entry_id in ids.items():
            if contact_id not in several and contact_id not in self._log:
                continue
            async with self._lock:
                try:
                    changed += await self._async_look(entry_id, contact_id, now)
                except _ERRORS as err:
                    failed += 1
                    _LOGGER.debug("Photo not read: %s", err)
        if changed or gone:
            await self._store.async_save(self._log)
        if changed:
            self.revision += 1
            async_dispatcher_send(self._hass, SIGNAL_CHANGED)
        self._cancel_retry()
        if failed:
            self._retry = async_call_later(self._hass, RETRY, self._async_retry)

    @callback
    def _async_retry(self, _: datetime) -> None:
        self._retry = None
        self._changed()

    async def _async_look(self, entry_id: str, contact_id: str, time: float) -> bool:
        """Note the contact's photo, and return whether anything was new."""
        entry = self._entries().get(entry_id)
        contact = entry.runtime_data.data.get(contact_id) if entry else None
        if contact is None:
            return False
        log = self._log.get(contact_id)
        seen = log["seen"] if log else []
        url = contact["photo"]
        if url and all(s["url"] != url for s in seen):
            photo = await entry.runtime_data.api.async_download_photo(url)
            digest = hashlib.sha256(photo).hexdigest()
            # The same picture can get a new address, and a late answer brings an old one.
            known = next((s for s in seen if s["hash"] == digest), None)
            if known:
                time = known["time"]
            elif log is None:
                time = UNKNOWN
            seen = [
                {"url": url, "hash": digest, "time": time},
                *(s for s in seen if s is not known),
            ][:MAX_SEEN]
        elif log:
            return False
        self._log[contact_id] = {"entry_id": entry_id, "seen": seen}
        return True

    async def async_copy(
        self, source: dict[str, str], entry: ContactsConfigEntry, contact_id: str
    ) -> None:
        """Copy a photo to another contact. The copy is as old as the original."""
        origin = self._entries().get(source["entry_id"])
        if origin is None:
            raise HomeAssistantError("Unknown account")
        async with self._lock:
            photo = await Writer(self._hass, origin).async_photo_of(
                source["contact_id"]
            )
            await self._async_look(
                source["entry_id"], source["contact_id"], dt_util.utcnow().timestamp()
            )
            original = origin.runtime_data.data[source["contact_id"]]
            await Writer(self._hass, entry).async_set_photo(contact_id, photo)
            try:
                # Look at both, so that the copy is not taken for a new photo later.
                self._log.setdefault(
                    contact_id, {"entry_id": entry.entry_id, "seen": []}
                )
                await self._async_look(
                    entry.entry_id, contact_id, self.time(original) or UNKNOWN
                )
                url = entry.runtime_data.data[contact_id]["photo"]
                for seen in self._log[contact_id]["seen"]:
                    if seen["url"] == url:
                        seen["copy_of"] = self.photo_id(original)
                self.revision += 1
            except _ERRORS as err:
                _LOGGER.debug("Copied photo not read: %s", err)
            await self._store.async_save(self._log)
