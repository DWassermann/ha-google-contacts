"""Serve the contacts page, and bring a new one to open browsers without a restart."""

from __future__ import annotations

import hashlib
import time
from http import HTTPStatus
from pathlib import Path

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN, SIGNAL_CHANGED

FOLDER = Path(__file__).parent
URL = f"/{DOMAIN}/panel.js"
# Files this young may still be being written.
SETTLED = 5
_PLACEHOLDER = "__VERSION__"

DATA_PAGE: HassKey[Page] = HassKey(f"{DOMAIN}_page")


def _digest(*parts: bytes) -> str:
    return hashlib.sha256(b"\0".join(parts)).hexdigest()[:16]


def _code() -> str:
    """Return a fingerprint of everything that Home Assistant loads only when it starts."""
    files = sorted(FOLDER.glob("*.py"))
    return _digest(*(part for f in files for part in (f.name.encode(), f.read_bytes())))


class Page:
    """The page's source, kept in memory so that it always fits the running code."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Set up without a source."""
        self._hass = hass
        self._running = ""
        self.version = ""
        self.source = ""

    async def async_load(self) -> None:
        """Read the page and remember which code is running."""

        def read() -> tuple[str, str]:
            return _code(), (FOLDER / "panel.js").read_text(encoding="utf-8")

        self._running, source = await self._hass.async_add_executor_job(read)
        self._use(source)

    def _use(self, source: str) -> None:
        self.version = _digest(source.encode())
        self.source = source.replace(_PLACEHOLDER, self.version)

    async def async_refresh(self) -> None:
        """Use the page of an update if it works with the code that is running.

        An update that changes more than the page waits for a restart.
        """

        def read() -> str | None:
            file = FOLDER / "panel.js"
            try:
                if time.time() - file.stat().st_mtime < SETTLED:
                    return None
                source = file.read_text(encoding="utf-8")
                if _digest(source.encode()) == self.version:
                    return None
                return source if _code() == self._running else None
            except OSError, UnicodeDecodeError:
                # In the middle of an update
                return None

        if source := await self._hass.async_add_executor_job(read):
            self._use(source)
            # Tells open pages, which then load themselves again.
            async_dispatcher_send(self._hass, SIGNAL_CHANGED)


class PageView(HomeAssistantView):
    """Hands out the page's source, which contains nothing personal."""

    url = URL
    name = f"{DOMAIN}:page"
    requires_auth = False

    def __init__(self, page: Page) -> None:
        """Remember the page."""
        self._page = page

    async def get(self, request: web.Request) -> web.Response:
        """Return the source, or that the browser's copy is still good."""
        etag = self._page.version
        # Browsers ask every time, so a new page is never missed.
        headers = {"Cache-Control": "no-cache", "ETag": f'"{etag}"'}
        if request.if_none_match and any(
            e.value in (etag, "*") for e in request.if_none_match
        ):
            return web.Response(status=HTTPStatus.NOT_MODIFIED, headers=headers)
        response = web.Response(
            text=self._page.source, content_type="text/javascript", headers=headers
        )
        response.enable_compression()
        return response
