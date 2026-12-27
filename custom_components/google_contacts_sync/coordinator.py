"""Keep a local copy of one account's contacts up to date."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import PERSON_FIELDS, ApiError, AuthError, PeopleApi, SyncTokenExpired
from .const import (
    CONF_GEOCODE,
    CONF_PERSON,
    CONTACT_FORMAT,
    DOMAIN,
    STORAGE_VERSION,
    UPDATE_INTERVAL,
)
from .contact import is_deleted, parse, previous_ids
from .geocode import DATA_GEOCODER

_LOGGER = logging.getLogger(__name__)

_FIELDS = f"{PERSON_FIELDS}#{CONTACT_FORMAT}"
LABELS_INTERVAL = timedelta(hours=1)

type ContactsConfigEntry = ConfigEntry[ContactsCoordinator]


def _store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}", private=True)


async def async_remove_store(hass: HomeAssistant, entry_id: str) -> None:
    """Delete the local copy."""
    await _store(hass, entry_id).async_remove()


class ContactsCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Contacts of one Google account, by id."""

    config_entry: ContactsConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: ContactsConfigEntry, api: PeopleApi
    ) -> None:
        """Set up the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
            always_update=False,
        )
        self.api = api
        self.labels: dict[str, str] = {}
        self._labels_read: datetime | None = None
        self._sync_token: str | None = None
        self._store = _store(hass, entry.entry_id)
        self.write_lock = asyncio.Lock()

    async def _async_setup(self) -> None:
        """Load the copy, unless it was made with other fields."""
        saved = await self._store.async_load()
        if saved and saved.get("fields") == _FIELDS:
            self.data = saved["contacts"]
            self.labels = saved["labels"]
            self._sync_token = saved["sync_token"]

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch what changed."""
        try:
            try:
                changes = await self.api.async_get_contacts(self._sync_token)
            except SyncTokenExpired:
                changes = await self.api.async_get_contacts(None)
            now = dt_util.utcnow()
            if self._labels_read is None or now - self._labels_read >= LABELS_INTERVAL:
                self.labels = await self.api.async_get_labels()
                self._labels_read = now
        except AuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except ApiError as err:
            raise UpdateFailed(str(err)) from err

        contacts = {} if changes.full else dict(self.data or {})
        for person in changes.people:
            for old in previous_ids(person):
                contacts.pop(old, None)
            if is_deleted(person):
                contacts.pop(person["resourceName"], None)
            else:
                contacts[person["resourceName"]] = parse(person)
        self._sync_token = changes.sync_token
        self._save()
        if self.config_entry.options.get(CONF_GEOCODE):
            self.hass.data[DATA_GEOCODER].async_queue(
                a["value"] for c in contacts.values() for a in c["addresses"]
            )
        return contacts

    @callback
    def async_apply(self, changes: dict[str, dict[str, Any] | None]) -> None:
        """Show what was just written. Google's own change list can lag behind by minutes."""
        contacts = dict(self.data)
        for contact_id, person in changes.items():
            if person is None:
                contacts.pop(contact_id, None)
            else:
                contacts[contact_id] = parse(person)
        self.async_set_updated_data(contacts)
        self._save()
        if self.config_entry.options.get(CONF_GEOCODE):
            self.hass.data[DATA_GEOCODER].async_queue(
                a["value"]
                for p in changes
                if p in contacts
                for a in contacts[p]["addresses"]
            )

    @callback
    def _save(self) -> None:
        self._store.async_delay_save(
            lambda: {
                "fields": _FIELDS,
                "sync_token": self._sync_token,
                "labels": self.labels,
                "contacts": self.data,
            },
            10,
        )

    @callback
    def async_contacts(self) -> list[dict[str, Any]]:
        """Return the contacts with label names, positions and their source."""
        entry = self.config_entry
        geocoder = (
            self.hass.data[DATA_GEOCODER] if entry.options.get(CONF_GEOCODE) else None
        )
        source = {
            "entry_id": entry.entry_id,
            "account": entry.title,
            "person": entry.options.get(CONF_PERSON),
        }
        result = []
        for contact in (self.data or {}).values():
            addresses = []
            for address in contact["addresses"]:
                position = geocoder.get(address["value"]) if geocoder else None
                if position:
                    address = address | {
                        "latitude": position[0],
                        "longitude": position[1],
                    }
                elif geocoder and geocoder.is_unknown(address["value"]):
                    address = address | {"not_found": True}
                addresses.append(address)
            result.append(
                contact
                | {
                    "addresses": addresses,
                    "labels": [
                        self.labels[label]
                        for label in contact["labels"]
                        if label in self.labels
                    ],
                    "source": source,
                }
            )
        return sorted(result, key=lambda c: c["name"].casefold())
