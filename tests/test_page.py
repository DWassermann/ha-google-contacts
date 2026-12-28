"""Test that a new page appears without a restart, but only if it fits."""

import shutil

import pytest

from custom_components.google_contacts_sync import page as page_module
from custom_components.google_contacts_sync.const import DOMAIN

from .test_writer import google, ws  # noqa: F401


@pytest.fixture
def folder(tmp_path, monkeypatch):
    """A copy of the integration that an update can replace."""
    copy = tmp_path / "copy"
    shutil.copytree(page_module.FOLDER, copy, ignore=shutil.ignore_patterns("__py*"))
    monkeypatch.setattr(page_module, "FOLDER", copy)
    monkeypatch.setattr(page_module, "SETTLED", 0)
    return copy


async def test_update(hass, ws, google, folder, hass_client_no_auth, monkeypatch):  # noqa: F811
    await ws("suggestions")
    client = await hass_client_no_auth()

    async def load(**headers):
        return await client.get(f"/{DOMAIN}/panel.js", headers=headers)

    first = await load()
    source, tag = await first.text(), first.headers["ETag"]
    assert first.content_type == "text/javascript"
    assert first.headers["Cache-Control"] == "no-cache"
    assert f"const VERSION = {tag};" in source
    assert (await load(**{"If-None-Match": tag})).status == 304

    await ws.client.send_json_auto_id({"type": f"{DOMAIN}/subscribe"})
    assert (await ws.client.receive_json())["success"]
    assert f'"{(await ws.client.receive_json())["event"]["version"]}"' == tag

    # An update of the page alone: open pages hear about it.
    file = folder / "panel.js"
    file.write_text(file.read_text() + "\n// new")
    monkeypatch.setattr(page_module, "SETTLED", 60)
    await hass.data[page_module.DATA_PAGE].async_refresh()
    assert (await load()).headers["ETag"] == tag  # still being written
    monkeypatch.setattr(page_module, "SETTLED", 0)
    await hass.data[page_module.DATA_PAGE].async_refresh()
    new = (await load(**{"If-None-Match": tag})).headers["ETag"]
    assert new != tag
    assert f'"{(await ws.client.receive_json())["event"]["version"]}"' == new

    # This one needs new code, so the page waits for a restart.
    file.write_text(file.read_text() + "\n// newer")
    (folder / "api.py").write_text("")
    await hass.data[page_module.DATA_PAGE].async_refresh()
    assert (await load()).headers["ETag"] == new
    file.unlink()
    await hass.data[page_module.DATA_PAGE].async_refresh()
    assert (await load()).status == 200
