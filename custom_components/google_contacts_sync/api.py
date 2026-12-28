"""Minimal async client for the Google People API."""

from __future__ import annotations

import asyncio
import base64
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError, ClientSession

from .const import PEOPLE_API

MAX_PHOTO_DOWNLOAD = 10_000_000

PERSON_FIELDS = ",".join(
    (
        "addresses",
        "biographies",
        "birthdays",
        "emailAddresses",
        "memberships",
        "metadata",
        "names",
        "nicknames",
        "organizations",
        "phoneNumbers",
        "photos",
        "relations",
        "urls",
        "userDefined",
    )
)


# Everything that can be written. Merging must not lose any of it.
WRITABLE_FIELDS = (
    "addresses",
    "biographies",
    "birthdays",
    "calendarUrls",
    "clientData",
    "emailAddresses",
    "events",
    "externalIds",
    "genders",
    "imClients",
    "interests",
    "locales",
    "locations",
    "memberships",
    "miscKeywords",
    "names",
    "nicknames",
    "occupations",
    "organizations",
    "phoneNumbers",
    "relations",
    "sipAddresses",
    "urls",
    "userDefined",
)


class ApiError(Exception):
    """The People API could not be reached or refused a request."""


class AuthError(ApiError):
    """Google no longer accepts the sign-in."""


class SyncTokenExpired(ApiError):
    """The sync token is too old, so a full read is needed."""


@dataclass(slots=True)
class Changes:
    """What one read returned."""

    people: list[dict[str, Any]]
    sync_token: str | None
    full: bool


class PeopleApi:
    """Read and write one account's contacts."""

    def __init__(
        self, session: ClientSession, get_token: Callable[[], Awaitable[str]]
    ) -> None:
        """Store the session and how to get a valid access token."""
        self._session = session
        self._get_token = get_token

    async def _get(
        self, path: str, params: dict[str, str] | list[tuple[str, str]]
    ) -> dict[str, Any]:
        return await self._request("GET", path, params)

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, str] | list[tuple[str, str]] | None = None,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {await self._get_token()}"}
        try:
            async with asyncio.timeout(60):
                async with self._session.request(
                    method,
                    f"{PEOPLE_API}/{path}",
                    params=params,
                    json=body,
                    headers=headers,
                ) as resp:
                    body = await resp.json(content_type=None)
                    status = resp.status
        except (ClientError, TimeoutError, ValueError) as err:
            raise ApiError(f"Could not reach Google: {err}") from err
        if status == 200 and isinstance(body, dict):
            return body
        error = body.get("error", {}) if isinstance(body, dict) else {}
        message = error.get("message") or f"HTTP {status}"
        if status == 401:
            raise AuthError(message)
        reasons = {d.get("reason") for d in error.get("details", [])}
        if (
            isinstance(params, dict)
            and "syncToken" in params
            and (status == 410 or "EXPIRED_SYNC_TOKEN" in reasons)
        ):
            raise SyncTokenExpired(message)
        raise ApiError(message)

    async def async_get_contacts(self, sync_token: str | None) -> Changes:
        """Return all contacts, or only the changes since sync_token."""
        params = {
            "personFields": PERSON_FIELDS,
            "pageSize": "1000",
            "requestSyncToken": "true",
        }
        if sync_token:
            params["syncToken"] = sync_token
        people: list[dict[str, Any]] = []
        while True:
            page = await self._get("people/me/connections", params)
            people.extend(page.get("connections", []))
            if not (token := page.get("nextPageToken")):
                return Changes(people, page.get("nextSyncToken"), not sync_token)
            params["pageToken"] = token

    async def async_get_labels(self) -> dict[str, str]:
        """Return the user's own labels by resource name."""
        labels: dict[str, str] = {}
        params = {"groupFields": "name,groupType", "pageSize": "1000"}
        while True:
            page = await self._get("contactGroups", params)
            for group in page.get("contactGroups", []):
                if group.get("groupType") == "USER_CONTACT_GROUP":
                    labels[group["resourceName"]] = group.get("name", "")
            if not (token := page.get("nextPageToken")):
                return labels
            params["pageToken"] = token

    async def async_find_people(self, ids: list[str]) -> dict[str, dict[str, Any]]:
        """Return the contacts that still exist, with everything that is saved on them."""
        found: dict[str, dict[str, Any]] = {}
        result = await self._get(
            "people:batchGet",
            [
                ("personFields", ",".join((*WRITABLE_FIELDS, "metadata", "photos"))),
                ("sources", "READ_SOURCE_TYPE_CONTACT"),
                *(("resourceNames", i) for i in ids),
            ],
        )
        for response in result.get("responses", []):
            if person := response.get("person"):
                found[response.get("requestedResourceName", person["resourceName"])] = (
                    person
                )
        return found

    async def async_get_people(self, ids: list[str]) -> list[dict[str, Any]]:
        """Return contacts in the order of ids."""
        found = await self.async_find_people(ids)
        if missing := [i for i in ids if i not in found]:
            raise ApiError(f"{len(missing)} of the contacts no longer exist")
        return [found[i] for i in ids]

    async def async_create(self, body: dict[str, Any]) -> dict[str, Any]:
        """Create a contact and return it."""
        return await self._request(
            "POST", "people:createContact", {"personFields": PERSON_FIELDS}, body
        )

    async def async_update(
        self, person: dict[str, Any], body: dict[str, Any]
    ) -> dict[str, Any]:
        """Replace the fields in body. Google refuses if the contact changed since person was read."""
        return await self._request(
            "PATCH",
            f"{person['resourceName']}:updateContact",
            {"updatePersonFields": ",".join(body), "personFields": PERSON_FIELDS},
            body
            | {
                "resourceName": person["resourceName"],
                "etag": person["etag"],
                "metadata": {"sources": person["metadata"]["sources"]},
            },
        )

    async def async_delete(self, contact_id: str) -> None:
        """Delete a contact."""
        await self._request("DELETE", f"{contact_id}:deleteContact")

    async def async_set_photo(self, contact_id: str, photo: bytes) -> dict[str, Any]:
        """Set a contact's photo and return the contact."""
        result = await self._request(
            "PATCH",
            f"{contact_id}:updateContactPhoto",
            body={
                "photoBytes": base64.b64encode(photo).decode(),
                "personFields": PERSON_FIELDS,
            },
        )
        return result["person"]

    async def async_delete_photo(self, contact_id: str) -> dict[str, Any]:
        """Remove a contact's photo and return the contact."""
        result = await self._request(
            "DELETE",
            f"{contact_id}:deleteContactPhoto",
            {"personFields": PERSON_FIELDS},
        )
        return result["person"]

    async def async_download_photo(self, url: str) -> bytes:
        """Download a contact photo, large enough to be used again.

        The address is public, so the access token is not sent along.
        """
        if not url.startswith("https://"):
            raise ApiError("The photo has no secure address")
        url = re.sub(r"=[^=/]*$", "", url) + "=s720"
        try:
            async with asyncio.timeout(60):
                async with self._session.get(url) as resp:
                    resp.raise_for_status()
                    photo = bytearray()
                    async for chunk in resp.content.iter_chunked(65536):
                        photo += chunk
                        if len(photo) > MAX_PHOTO_DOWNLOAD:
                            raise ApiError("The photo is too large")
                    return bytes(photo)
        except (ClientError, TimeoutError) as err:
            raise ApiError("The photo could not be downloaded") from err
