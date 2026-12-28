"""Carry out changes at Google, with a backup before anything is lost."""

from __future__ import annotations

import asyncio
import base64
import logging
from typing import Any
from uuid import uuid4

from aiohttp import ClientError
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.hass_dict import HassKey

from .api import ApiError
from .changes import (
    contents,
    difference,
    edited,
    merged,
    normalized,
    preview,
    restored,
    shown_values,
)
from .const import DOMAIN, STORAGE_VERSION
from .contact import parse, updated
from .coordinator import ContactsConfigEntry, ContactsCoordinator
from .matching import pair_key
from .relations import mirrored

_LOGGER = logging.getLogger(__name__)

MAX_BACKUPS = 30
MAX_MERGE = 8
# Google allows about 90 changes per minute.
WRITE_PAUSE = 0.7

DATA_JOURNAL: HassKey[Journal] = HassKey(f"{DOMAIN}_journal")


class ChangedMeanwhile(HomeAssistantError):
    """The contact is no longer what the user was looking at."""


class Journal:
    """Backups of merged and deleted contacts, and pairs that are not the same person."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Set up the empty journal."""
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.journal", private=True
        )
        self.backups: list[dict[str, Any]] = []
        self.dismissed: set[str] = set()
        # Pairs that are the same person because the user said so
        self.linked: set[str] = set()

    async def async_load(self) -> None:
        """Load the journal."""
        saved = await self._store.async_load() or {}
        self.backups = saved.get("backups", [])
        self.dismissed = set(saved.get("dismissed", []))
        self.linked = set(saved.get("linked", []))

    async def async_save(self) -> None:
        """Write it to disk now, since a backup only counts once it is there."""
        await self._store.async_save(
            {
                "backups": self.backups,
                "dismissed": sorted(self.dismissed),
                "linked": sorted(self.linked),
            }
        )

    async def async_add(self, backup: dict[str, Any]) -> None:
        """Add a backup."""
        self.backups = [backup, *self.backups][:MAX_BACKUPS]
        await self.async_save()

    async def async_dismiss(self, ids: list[str]) -> None:
        """Remember that these are different people."""
        pairs = {pair_key(a, b) for i, a in enumerate(ids) for b in ids[i + 1 :]}
        self.dismissed |= pairs
        self.linked -= pairs
        await self.async_save()

    async def async_link(self, one: str, two: str) -> None:
        """Remember that these are the same person, whatever was said before."""
        pair = pair_key(one, two)
        self.linked.add(pair)
        self.dismissed = {
            d for d in self.dismissed if d != pair and not d.startswith(f"keep:{pair}:")
        }
        await self.async_save()

    async def async_ignore(self, key: str) -> None:
        """Remember that two accounts may differ in this."""
        pair = key.rsplit(":", 1)[0]
        self.dismissed = {d for d in self.dismissed if not d.startswith(f"{pair}:")}
        self.dismissed.add(key)
        await self.async_save()

    async def async_leave(self, keys: list[str]) -> None:
        """Remember addresses that stay as they are."""
        self.dismissed |= set(keys)
        await self.async_save()

    async def async_forget(self, entry_id: str) -> None:
        """Delete a removed account's backups."""
        self.backups = [b for b in self.backups if b["entry_id"] != entry_id]
        await self.async_save()


def _photo_url(person: dict[str, Any]) -> str | None:
    contact = parse(person)
    return contact["photo"] if contact["own_photo"] else None


class Writer:
    """Writes to one account, one change at a time, as Google asks."""

    def __init__(self, hass: HomeAssistant, entry: ContactsConfigEntry) -> None:
        """Remember the account."""
        self._hass = hass
        self._entry = self.entry = entry
        self._coordinator: ContactsCoordinator = entry.runtime_data
        self._api = self._coordinator.api
        self._journal = hass.data[DATA_JOURNAL]

    async def async_save(
        self,
        contact_id: str | None,
        seen: str | None,
        changes: dict[str, Any],
        *,
        backup: bool = False,
    ) -> str:
        """Create or change a contact and return its id."""
        async with self._coordinator.write_lock:
            if contact_id is None:
                body = {f: v for f, v in edited({}, changes).items() if v}
                if not body:
                    raise HomeAssistantError("The contact is empty")
                person = await self._api.async_create(body)
            else:
                [person] = await self._api.async_get_people([contact_id])
                if seen and updated(person) != seen:
                    self._coordinator.async_apply({contact_id: person})
                    raise ChangedMeanwhile("The contact was changed somewhere else")
                if backup:
                    await self._async_backup("sync", person, [])
                body = difference(person, edited(person, changes))
                if not body:
                    return contact_id
                person = await self._api.async_update(person, body)
            self._coordinator.async_apply({person["resourceName"]: person})
            return person["resourceName"]

    async def async_mirror(
        self, contact_id: str, before: dict[str, Any] | None
    ) -> list[str]:
        """Enter changed relationships on the other side. Return where that failed."""
        contacts = self._coordinator.async_contacts()
        after = next((c for c in contacts if c["id"] == contact_id), None)
        if after is None:
            return []
        failed = []
        for other, relations in await self._hass.async_add_executor_job(
            mirrored, contacts, before, after
        ):
            try:
                await self.async_save(
                    other["id"], other["updated"], {"relations": relations}
                )
            except (ApiError, HomeAssistantError, ClientError) as err:
                _LOGGER.debug("Relationship not entered on the other side: %s", err)
                failed.append(other["name"])
        return failed

    async def _async_backup(
        self, action: str, kept: dict[str, Any] | None, deleted: list[dict[str, Any]]
    ) -> dict[str, Any]:
        people = [p for p in (kept, *deleted) if p]
        photos = {}
        for person in people:
            if url := _photo_url(person):
                photo = await self._api.async_download_photo(url)
                photos[person["resourceName"]] = base64.b64encode(photo).decode()
        backup = {
            "id": uuid4().hex,
            "entry_id": self._entry.entry_id,
            "time": dt_util.utcnow().isoformat(),
            "action": action,
            "names": [parse(p)["name"] for p in people],
            "kept": kept,
            "deleted": deleted,
            "photos": photos,
        }
        await self._journal.async_add(backup)
        return backup

    async def async_delete(self, contact_id: str) -> None:
        """Delete a contact."""
        async with self._coordinator.write_lock:
            people = await self._api.async_get_people([contact_id])
            await self._async_backup("delete", None, people)
            await self._api.async_delete(contact_id)
            self._coordinator.async_apply({contact_id: None})

    async def async_set_photo(self, contact_id: str, photo: bytes | None) -> None:
        """Set or remove a photo."""
        async with self._coordinator.write_lock:
            person = await (
                self._api.async_set_photo(contact_id, photo)
                if photo
                else self._api.async_delete_photo(contact_id)
            )
            self._coordinator.async_apply({contact_id: person})

    @callback
    def check_own(self, ids: list[str]) -> None:
        """Make sure that at least one of the contacts is in this account."""
        if not any(i in self._coordinator.data for i in ids):
            raise HomeAssistantError("None of the contacts is in this account")

    async def async_photo_of(self, contact_id: str) -> bytes:
        """Return the photo of a contact in this account."""
        url = (self._coordinator.data.get(contact_id) or {}).get("photo")
        if not url:
            raise HomeAssistantError("The contact has no photo")
        return await self._api.async_download_photo(url)

    async def _async_people(self, ids: list[str]) -> list[dict[str, Any]]:
        if not 2 <= len(set(ids)) == len(ids) <= MAX_MERGE:
            raise HomeAssistantError(f"Choose 2 to {MAX_MERGE} contacts")
        people = await self._api.async_get_people(ids)
        # Keep the contact with the most details, so that the least has to be moved.
        return sorted(people, key=lambda p: -sum(len(v) for v in contents(p).values()))

    async def async_preview(
        self, ids: list[str], name_from: str | None
    ) -> dict[str, Any]:
        """Return how the merged contact would look."""
        people = await self._async_people(ids)
        result = preview(people[0], merged(people, name_from))
        photos = [
            {"id": p["resourceName"], "photo": url}
            for p in people
            if (url := _photo_url(p))
        ]
        return {
            "contact": result,
            "photos": photos,
            "seen": {p["resourceName"]: updated(p) for p in people},
        }

    async def async_merge(
        self,
        ids: list[str],
        name_from: str | None,
        photo_from: str | None,
        seen: dict[str, str],
    ) -> str:
        """Move everything onto one contact, then delete the others."""
        async with self._coordinator.write_lock:
            people = await self._async_people(ids)
            if {p["resourceName"]: updated(p) for p in people} != seen:
                raise ChangedMeanwhile("A contact was changed somewhere else")
            kept, *others = people
            kept_id = kept["resourceName"]
            backup = await self._async_backup("merge", kept, others)

            person = None
            if body := difference(kept, merged(people, name_from)):
                person = await self._api.async_update(kept, body)
            photos = backup["photos"]
            if photo_from not in photos:
                photo_from = kept_id if kept_id in photos else next(iter(photos), None)
            if photo_from and photo_from != kept_id:
                person = await self._api.async_set_photo(
                    kept_id, base64.b64decode(photos[photo_from])
                )
            if person:
                self._coordinator.async_apply({kept_id: person})
            # Only now is everything safe on the contact that stays.
            for other in others:
                await self._api.async_delete(other["resourceName"])
                self._coordinator.async_apply({other["resourceName"]: None})
            return kept_id

    async def async_normalize(
        self, batch: str, items: list[dict[str, str]]
    ) -> dict[str, int]:
        """Spell addresses and numbers differently. All steps of one batch are undone together."""
        by_contact: dict[str, list[dict[str, str]]] = {}
        for item in items:
            by_contact.setdefault(item["contact_id"], []).append(item)
        done = 0
        async with self._coordinator.write_lock:
            found = await self._api.async_find_people(list(by_contact))
            for contact_id, person in found.items():
                chosen = by_contact[contact_id]
                body = difference(person, normalized(person, chosen))
                if updated(person) != chosen[0]["seen"] or not body:
                    self._coordinator.async_apply({contact_id: person})
                    continue
                action = next(
                    (
                        name
                        for key, name in (
                            ("phone", "phones"),
                            ("relation", "relations"),
                        )
                        if key in chosen[0]
                    ),
                    "addresses",
                )
                backup = self._batch_backup(batch, action)
                step = {
                    "id": contact_id,
                    "before": {f: contents(person).get(f, []) for f in body},
                    "after": None,
                }
                backup["people"].append(step)
                backup["names"].append(parse(person)["name"])
                await self._journal.async_save()
                person = await self._api.async_update(person, body)
                step["after"] = shown_values(person)
                await self._journal.async_save()
                self._coordinator.async_apply({contact_id: person})
                done += 1
                await asyncio.sleep(WRITE_PAUSE)
        return {"done": done, "skipped": len(by_contact) - done}

    def _batch_backup(self, batch: str, action: str) -> dict[str, Any]:
        for backup in self._journal.backups:
            if backup["id"] == batch:
                if backup["entry_id"] != self._entry.entry_id or "people" not in backup:
                    raise HomeAssistantError("Unknown batch")
                return backup
        backup = {
            "id": batch,
            "entry_id": self._entry.entry_id,
            "time": dt_util.utcnow().isoformat(),
            "action": action,
            "names": [],
            "kept": None,
            "deleted": [],
            "photos": {},
            "people": [],
        }
        self._journal.backups = [backup, *self._journal.backups][:MAX_BACKUPS]
        return backup

    async def _async_undo_batch(self, backup: dict[str, Any]) -> None:
        while backup["people"]:
            step = backup["people"][0]
            for now in (await self._api.async_find_people([step["id"]])).values():
                before, after = step["before"], step["after"]
                if isinstance(before, list):
                    # Saved by version 0.10, which knew only addresses
                    before = {"addresses": before}
                    after = after and {"addresses": after}
                shown = shown_values(now)
                # Leave alone what was changed again since.
                body = {
                    field: values
                    for field, values in before.items()
                    if after is None or after[field] == shown[field]
                }
                if body := difference(now, body):
                    person = await self._api.async_update(now, body)
                    self._coordinator.async_apply({step["id"]: person})
                    await asyncio.sleep(WRITE_PAUSE)
            backup["people"].pop(0)
            await self._journal.async_save()

    async def async_undo(self, backup_id: str) -> None:
        """Bring back what a merge or a deletion changed."""
        async with self._coordinator.write_lock:
            backup = next(
                (
                    b
                    for b in self._journal.backups
                    if b["id"] == backup_id and b["entry_id"] == self._entry.entry_id
                ),
                None,
            )
            if backup is None:
                raise HomeAssistantError("This backup no longer exists")
            if "people" in backup:
                await self._async_undo_batch(backup)
            # Each step is ticked off, so that trying again never creates a contact twice.
            while backup["deleted"]:
                before = backup["deleted"][0]
                # A merge that failed halfway may not have deleted it.
                if await self._api.async_find_people([before["resourceName"]]):
                    backup["deleted"].pop(0)
                    await self._journal.async_save()
                    continue
                person = await self._api.async_create(contents(before))
                backup["deleted"].pop(0)
                await self._journal.async_save()
                if photo := backup["photos"].get(before["resourceName"]):
                    person = await self._api.async_set_photo(
                        person["resourceName"], base64.b64decode(photo)
                    )
                self._coordinator.async_apply({person["resourceName"]: person})
            if before := backup["kept"]:
                kept_id = before["resourceName"]
                [now] = await self._api.async_get_people([kept_id])
                person = None
                if body := restored(now, before):
                    person = await self._api.async_update(now, body)
                if photo := backup["photos"].get(kept_id):
                    person = await self._api.async_set_photo(
                        kept_id, base64.b64decode(photo)
                    )
                elif _photo_url(now):
                    person = await self._api.async_delete_photo(kept_id)
                if person:
                    self._coordinator.async_apply({kept_id: person})
            self._journal.backups.remove(backup)
            await self._journal.async_save()
