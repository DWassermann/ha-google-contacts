"""Minimal async client for the Google People API. This version only reads."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError, ClientSession

from .const import PEOPLE_API

PERSON_FIELDS = ",".join(
    (
        "addresses",
        "birthdays",
        "emailAddresses",
        "memberships",
        "metadata",
        "names",
        "nicknames",
        "organizations",
        "phoneNumbers",
        "photos",
    )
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
    """Read one account's contacts."""

    def __init__(
        self, session: ClientSession, get_token: Callable[[], Awaitable[str]]
    ) -> None:
        """Store the session and how to get a valid access token."""
        self._session = session
        self._get_token = get_token

    async def _get(self, path: str, params: dict[str, str]) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {await self._get_token()}"}
        try:
            async with asyncio.timeout(60):
                async with self._session.get(
                    f"{PEOPLE_API}/{path}", params=params, headers=headers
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
        if "syncToken" in params and (status == 410 or "EXPIRED_SYNC_TOKEN" in reasons):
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
