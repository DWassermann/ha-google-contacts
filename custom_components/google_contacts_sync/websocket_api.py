"""What dashboard cards and the contacts page talk to."""

from __future__ import annotations

import base64
import binascii
from collections.abc import Awaitable, Callable
from functools import wraps
from typing import Any

import voluptuous as vol
from aiohttp import ClientError
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)
from homeassistant.helpers.update_coordinator import UpdateFailed
from homeassistant.loader import async_get_loaded_integration

from . import phones, relations
from .addresses import DATA_SEARCH, ignore_key, proposals
from .api import ApiError
from .const import (
    CONF_ADDRESS_SEARCH,
    CONF_EDITORS,
    CONF_GEOCODE,
    CONF_PERSON,
    DOMAIN,
    SIGNAL_CHANGED,
)
from .contact import without_ibans
from .coordinator import ContactsConfigEntry
from .geocode import DATA_GEOCODER, SIGNAL_GEOCODED
from .matching import account_differences, duplicates, photo_suggestions, same_people
from .photos import DATA_PHOTOS
from .writer import DATA_JOURNAL, ChangedMeanwhile, Writer

MAX_PHOTO = 3_000_000

_TEXT = vol.All(str, vol.Length(max=2000))
_VALUES = [
    vol.Schema(
        {vol.Required("value"): _TEXT, vol.Optional("type"): _TEXT},
        extra=vol.REMOVE_EXTRA,
    )
]
_ADDRESSES = [
    vol.Schema(
        {vol.Required("value"): _TEXT}
        | {
            vol.Optional(key): _TEXT
            for key in (
                "type",
                "original",
                "street",
                "extended",
                "postal_code",
                "city",
                "country",
            )
        },
        extra=vol.REMOVE_EXTRA,
    )
]
CHANGES = vol.Schema(
    {
        vol.Optional("given_name"): _TEXT,
        vol.Optional("family_name"): _TEXT,
        vol.Optional("nickname"): _TEXT,
        vol.Optional("aliases"): vol.All([_TEXT], vol.Length(max=20)),
        vol.Optional("ibans"): vol.All(
            [vol.Match(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$")], vol.Length(max=10)
        ),
        vol.Optional("company"): _TEXT,
        vol.Optional("job_title"): _TEXT,
        vol.Optional("emails"): _VALUES,
        vol.Optional("phones"): _VALUES,
        vol.Optional("links"): _VALUES,
        vol.Optional("relations"): _VALUES,
        vol.Optional("addresses"): _ADDRESSES,
        vol.Optional("birthday"): vol.Any(
            "", vol.Match(r"^(\d{4}|-)-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
        ),
        vol.Optional("note"): vol.All(str, vol.Length(max=20000)),
    }
)


@callback
def _entries(hass: HomeAssistant) -> list[ContactsConfigEntry]:
    return hass.config_entries.async_loaded_entries(DOMAIN)


@callback
def async_all_contacts(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Return the contacts of every loaded account, as everyone may see them."""
    return [
        without_ibans(c)
        for e in _entries(hass)
        for c in e.runtime_data.async_contacts()
    ]


@callback
def _can_edit(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    entry: ContactsConfigEntry,
) -> bool:
    """Administrators may change every account, everyone else theirs and shared ones."""
    if connection.user.is_admin:
        return True
    allowed = [entry.options.get(CONF_PERSON), *entry.options.get(CONF_EDITORS, [])]
    return any(
        person.attributes.get("user_id") == connection.user.id
        for entity_id in allowed
        if entity_id and (person := hass.states.get(entity_id))
    )


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the commands."""
    for command in (
        ws_subscribe,
        ws_locate,
        ws_save,
        ws_delete,
        ws_photo,
        ws_suggestions,
        ws_merge_preview,
        ws_merge,
        ws_dismiss,
        ws_link,
        ws_ignore,
        ws_undo,
        ws_address_search,
        ws_address_complete,
        ws_address_apply,
        ws_address_ignore,
    ):
        websocket_api.async_register_command(hass, command)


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
    last: dict[str, Any] | None = None

    @callback
    def send() -> None:
        nonlocal last
        event = {
            # A page that was open during an update is an old one, and loads itself again.
            "version": str(async_get_loaded_integration(hass, DOMAIN).version),
            "photos": hass.data[DATA_PHOTOS].revision,
            "contacts": [
                c if _can_edit(hass, connection, e) else without_ibans(c)
                for e in _entries(hass)
                for c in e.runtime_data.async_contacts()
            ],
            "accounts": [
                {
                    "entry_id": e.entry_id,
                    "account": e.title,
                    "person": e.options.get(CONF_PERSON),
                    "country": hass.config.country,
                    "can_edit": _can_edit(hass, connection, e),
                    "address_search": bool(e.options.get(CONF_ADDRESS_SEARCH)),
                }
                for e in _entries(hass)
            ],
        }
        if event != last:
            last = event
            connection.send_event(msg["id"], event)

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


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/locate",
        vol.Required("address"): vol.All(str, vol.Length(min=3, max=300)),
    }
)
@websocket_api.async_response
async def ws_locate(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the position of any address, for example an appointment's."""
    if not any(e.options.get(CONF_GEOCODE) for e in _entries(hass)):
        connection.send_error(msg["id"], "not_allowed", "Looking up addresses is off")
        return
    try:
        position = await hass.data[DATA_GEOCODER].async_locate(msg["address"].strip())
    except ClientError, TimeoutError, ValueError, KeyError:
        connection.send_error(msg["id"], "unavailable", "OpenStreetMap did not answer")
        return
    connection.send_result(msg["id"], {"position": position})


type _Handler = Callable[[HomeAssistant, Writer, dict[str, Any]], Awaitable[Any]]


def _writes(
    schema: dict[Any, Any],
) -> Callable[[_Handler], websocket_api.const.WebSocketCommandHandler]:
    """Turn a function into a command for one account that the user may change."""

    def decorate(func: _Handler) -> websocket_api.const.WebSocketCommandHandler:
        @websocket_api.websocket_command(schema | {vol.Required("entry_id"): str})
        @websocket_api.async_response
        @wraps(func)
        async def handler(
            hass: HomeAssistant,
            connection: websocket_api.ActiveConnection,
            msg: dict[str, Any],
        ) -> None:
            entry = next(
                (e for e in _entries(hass) if e.entry_id == msg["entry_id"]), None
            )
            if entry is None:
                connection.send_error(msg["id"], "not_found", "Unknown account")
                return
            if not _can_edit(hass, connection, entry):
                connection.send_error(
                    msg["id"], "unauthorized", "This is someone else's account"
                )
                return
            try:
                result = await func(hass, Writer(hass, entry), msg)
            except ChangedMeanwhile as err:
                connection.send_error(msg["id"], "changed_meanwhile", str(err))
            except (ApiError, UpdateFailed) as err:
                connection.send_error(msg["id"], "google_error", str(err))
            except HomeAssistantError as err:
                connection.send_error(msg["id"], "failed", str(err))
            else:
                connection.send_result(msg["id"], result)

        return handler

    return decorate


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/save",
        vol.Optional("contact_id"): str,
        # Overwrites something, so keep what was there for undoing it.
        vol.Optional("backup"): bool,
        vol.Optional("seen"): str,
        vol.Required("changes"): CHANGES,
    }
)
async def ws_save(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> Any:
    """Create or change a contact."""
    before = writer.entry.runtime_data.data.get(msg.get("contact_id"))
    contact_id = await writer.async_save(
        msg.get("contact_id"),
        msg.get("seen"),
        msg["changes"],
        backup=msg.get("backup", False),
    )
    failed = []
    if msg["changes"].keys() & {"relations", "given_name", "family_name"}:
        if before:
            before = before | {"source": {"entry_id": writer.entry.entry_id}}
        failed = await writer.async_mirror(contact_id, before)
    return {"contact_id": contact_id, "failed": failed}


@_writes({vol.Required("type"): f"{DOMAIN}/delete", vol.Required("contact_id"): str})
async def ws_delete(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> None:
    """Delete a contact."""
    await writer.async_delete(msg["contact_id"])


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/photo",
        vol.Required("contact_id"): str,
        vol.Exclusive("data", "photo"): vol.All(str, vol.Length(max=MAX_PHOTO)),
        vol.Exclusive("from", "photo"): {
            vol.Required("entry_id"): str,
            vol.Required("contact_id"): str,
        },
        vol.Exclusive("remove", "photo"): True,
    }
)
async def ws_photo(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> None:
    """Set a photo, take over another contact's photo, or remove it."""
    photo = None
    if "data" in msg:
        try:
            photo = base64.b64decode(msg["data"], validate=True)
        except binascii.Error as err:
            raise HomeAssistantError("Not a valid photo") from err
        if not photo.startswith((b"\xff\xd8\xff", b"\x89PNG")):
            raise HomeAssistantError("Only JPEG and PNG photos work")
    elif source := msg.get("from"):
        await hass.data[DATA_PHOTOS].async_copy(source, writer.entry, msg["contact_id"])
        return
    elif not msg.get("remove"):
        raise HomeAssistantError("No photo given")
    await writer.async_set_photo(msg["contact_id"], photo)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/suggestions"})
@websocket_api.async_response
async def ws_suggestions(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return duplicates, photos from other accounts, and what can be undone."""
    entries = [e for e in _entries(hass) if _can_edit(hass, connection, e)]
    journal = hass.data[DATA_JOURNAL]
    own = {e.entry_id for e in entries}
    lists = {e.entry_id: e.runtime_data.async_contacts() for e in entries}
    photos = hass.data[DATA_PHOTOS]
    # IBANs are compared only between accounts that this user may change. None: hidden.
    everything = [
        c
        | {"photo_time": photos.time(c), "photo_id": photos.photo_id(c)}
        | ({} if e.entry_id in own else {"ibans": None})
        for e in _entries(hass)
        for c in e.runtime_data.async_contacts()
    ]
    dismissed, linked = set(journal.dismissed), set(journal.linked)

    def find() -> dict[str, Any]:
        return {
            "duplicates": [
                group | {"entry_id": entry_id}
                for entry_id, contacts in lists.items()
                for group in duplicates(contacts, dismissed, linked)
            ],
            "same": same_people(everything, dismissed, linked=linked),
            # Only these are one entry in the list.
            "identical": same_people(
                everything, dismissed, only_identical=True, linked=linked
            ),
            "accounts": account_differences(everything, own, dismissed, linked),
            "photos": [
                s for s in photo_suggestions(everything, linked) if s["entry_id"] in own
            ],
            "phones": [
                {"entry_id": entry_id, "items": numbers}
                for entry_id, contacts in lists.items()
                if (
                    numbers := phones.proposals(
                        contacts, hass.config.country, dismissed
                    )
                )
            ],
            "relations": [
                {"entry_id": entry_id, "items": missing}
                for entry_id, contacts in lists.items()
                if (missing := relations.proposals(contacts, dismissed))
            ],
            "addresses": [
                {
                    "entry_id": entry_id,
                    "items": found[0],
                    # The postcode or the town is missing. Perhaps it can be found online.
                    "incomplete": len(found[1]),
                    "open": [
                        {
                            "contact_id": contact["id"],
                            "original": address["value"],
                            "key": ignore_key(contact["id"], address["value"]),
                        }
                        for contact, address, _ in found[1]
                    ],
                }
                for entry_id, contacts in lists.items()
                if any(
                    found := proposals(
                        contacts, everything, hass.config.country, dismissed
                    )
                )
            ],
        }

    result = await hass.async_add_executor_job(find)
    result["undo"] = [
        {k: b[k] for k in ("id", "entry_id", "time", "action", "names")}
        for b in journal.backups
        if b["entry_id"] in own
    ]
    connection.send_result(msg["id"], result)


_IDS = vol.All([vol.All(str, vol.Length(max=100))], vol.Length(min=2, max=8))


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/merge_preview",
        vol.Required("ids"): _IDS,
        vol.Optional("name_from"): str,
    }
)
async def ws_merge_preview(
    hass: HomeAssistant, writer: Writer, msg: dict[str, Any]
) -> Any:
    """Return how the merged contact would look, without changing anything."""
    return await writer.async_preview(msg["ids"], msg.get("name_from"))


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/merge",
        vol.Required("ids"): _IDS,
        vol.Required("seen"): {str: str},
        vol.Optional("name_from"): str,
        vol.Optional("photo_from"): str,
    }
)
async def ws_merge(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> Any:
    """Merge contacts."""
    return {
        "contact_id": await writer.async_merge(
            msg["ids"], msg.get("name_from"), msg.get("photo_from"), msg["seen"]
        )
    }


@_writes({vol.Required("type"): f"{DOMAIN}/dismiss", vol.Required("ids"): _IDS})
async def ws_dismiss(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> None:
    """Remember that these are different people."""
    writer.check_own(msg["ids"])
    await hass.data[DATA_JOURNAL].async_dismiss(msg["ids"])


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/link",
        vol.Required("ids"): vol.All(_IDS, vol.Length(min=2, max=2), vol.Unique()),
    }
)
async def ws_link(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> None:
    """Remember that two contacts are the same person."""
    writer.check_own(msg["ids"])
    if not set(msg["ids"]) <= {c["id"] for c in async_all_contacts(hass)}:
        raise HomeAssistantError("Unknown contact")
    await hass.data[DATA_JOURNAL].async_link(*msg["ids"])
    # Their photos are compared from now on.
    async_dispatcher_send(hass, SIGNAL_CHANGED)


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/ignore",
        vol.Required("key"): vol.All(
            str, vol.Match(r"^keep:[\w/|-]{1,300}:[0-9a-f]{16}$")
        ),
    }
)
async def ws_ignore(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> None:
    """Leave the accounts as they are."""
    writer.check_own(msg["key"].split(":")[1].split("|"))
    await hass.data[DATA_JOURNAL].async_ignore(msg["key"])


@_writes({vol.Required("type"): f"{DOMAIN}/undo", vol.Required("backup_id"): str})
async def ws_undo(hass: HomeAssistant, writer: Writer, msg: dict[str, Any]) -> None:
    """Undo a merge or a deletion."""
    await writer.async_undo(msg["backup_id"])


def _batch_item(*parts: str, optional: tuple[str, ...] = ()) -> vol.Schema:
    return vol.Schema(
        {vol.Required(key): _TEXT for key in ("contact_id", "seen", "original", *parts)}
        | {vol.Optional(key): _TEXT for key in optional},
        extra=vol.REMOVE_EXTRA,
    )


def _online(writer: Writer) -> None:
    if not writer.entry.options.get(CONF_ADDRESS_SEARCH):
        raise HomeAssistantError("Searching addresses online is off for this account")


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/address_search",
        vol.Required("query"): vol.All(str, vol.Length(min=3, max=200)),
    }
)
async def ws_address_search(
    hass: HomeAssistant, writer: Writer, msg: dict[str, Any]
) -> list[dict[str, Any]]:
    """Suggest addresses for what was typed so far."""
    _online(writer)
    try:
        return await hass.data[DATA_SEARCH].async_search(
            msg["query"], writer.entry.entry_id
        )
    except (ClientError, TimeoutError, ValueError, LookupError, TypeError) as err:
        raise HomeAssistantError("The address search did not answer") from err


@_writes({vol.Required("type"): f"{DOMAIN}/address_complete"})
async def ws_address_complete(
    hass: HomeAssistant, writer: Writer, msg: dict[str, Any]
) -> list[dict[str, Any]]:
    """Look up missing postcodes and towns, and propose what was found."""
    _online(writer)
    dismissed = set(hass.data[DATA_JOURNAL].dismissed)
    _, incomplete = await hass.async_add_executor_job(
        proposals,
        writer.entry.runtime_data.async_contacts(),
        async_all_contacts(hass),
        hass.config.country,
        dismissed,
    )
    try:
        return await hass.data[DATA_SEARCH].async_complete(incomplete)
    except (ClientError, TimeoutError, ValueError, LookupError, TypeError) as err:
        raise HomeAssistantError("The address search did not answer") from err


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/address_apply",
        # Several calls with the same batch are undone together.
        vol.Required("batch"): vol.Match(r"^[0-9a-f]{32}$"),
        vol.Required("items"): vol.All(
            [
                vol.Any(
                    _batch_item("phone"),
                    _batch_item("relation", optional=("was",)),
                    _batch_item("street", "postal_code", "city"),
                )
            ],
            vol.Length(min=1, max=20),
        ),
    }
)
async def ws_address_apply(
    hass: HomeAssistant, writer: Writer, msg: dict[str, Any]
) -> dict[str, int]:
    """Write addresses or numbers the way they were proposed."""
    return await writer.async_normalize(msg["batch"], msg["items"])


@_writes(
    {
        vol.Required("type"): f"{DOMAIN}/address_ignore",
        vol.Required("keys"): vol.All(
            [vol.Match(r"^(adr|tel|rel):[\w/-]{1,100}:[0-9a-f]{16}$")],
            vol.Length(min=1, max=500),
        ),
    }
)
async def ws_address_ignore(
    hass: HomeAssistant, writer: Writer, msg: dict[str, Any]
) -> None:
    """Leave addresses as they are."""
    writer.check_own([key.split(":")[1] for key in msg["keys"]])
    await hass.data[DATA_JOURNAL].async_leave(msg["keys"])
