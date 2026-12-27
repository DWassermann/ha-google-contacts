"""Test copying photos between accounts."""

import copy
from unittest.mock import patch

import pytest

from custom_components.google_contacts_sync import photos as module
from custom_components.google_contacts_sync.api import PeopleApi
from custom_components.google_contacts_sync.photos import DATA_PHOTOS
from custom_components.google_contacts_sync.writer import DATA_JOURNAL

from .test_writer import Google

ONE, TWO, THREE = b"\xff\xd8one", b"\xff\xd8two", b"\xff\xd8three"


@pytest.fixture
def googles(monkeypatch):
    """Two accounts, told apart by their token. Copies are compressed again."""
    monkeypatch.setattr(module, "PAUSE", 0)
    fakes = {"token-jane": Google(), "token-john": Google()}
    fakes["token-john"].count = 1000

    async def request(api, *args, **kwargs):
        return await fakes[await api._get_token()].request(api, *args, **kwargs)

    async def download(api, url):
        return await fakes["token-jane"].download(api, url)

    with (
        patch.object(PeopleApi, "_request", request),
        patch.object(PeopleApi, "async_download_photo", download),
    ):
        yield fakes["token-jane"], fakes["token-john"]


def put(google, contact_id, photo, query=""):
    google.people[contact_id]["photos"] = (
        [{"url": f"https://photos{query}/{photo.hex()}=s100"}] if photo else []
    )
    google.touch(google.people[contact_id])


def photo(google, contact_id):
    urls = [p["url"] for p in google.people[contact_id].get("photos", [])]
    return bytes.fromhex(urls[0].split("/")[-1].split("=")[0]) if urls else None


@pytest.fixture
def sync(hass, make_entry, googles):
    """Set up both accounts and return a function that reads and syncs."""
    entries = []

    async def run(jane=True, john=True):
        if not entries:
            entries.append(make_entry("jane", sync_photos=jane))
            entries.append(make_entry("john", sync_photos=john))
            await hass.config_entries.async_setup(entries[0].entry_id)
            await hass.async_block_till_done()
        for entry in entries:
            await entry.runtime_data.async_refresh()
        await hass.data[DATA_PHOTOS].async_run()
        await hass.async_block_till_done()

    run.entries = entries
    return run


def writes(google):
    return [p for m, p in google.log if "Photo" in p]


async def test_fill_replace_remove(hass, googles, sync):
    jane, john = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    c, d = jane.add("Max Muster"), john.add("Max Muster")
    e, f = jane.add("Anna Muster"), john.add("Anna Beispiel")
    put(jane, a, ONE)
    put(jane, c, ONE)
    put(john, d, TWO)
    put(jane, e, ONE)
    await sync()
    assert photo(john, b) == ONE
    # Two different photos stay, and nothing goes to someone else.
    assert (photo(jane, c), photo(john, d)) == (ONE, TWO)
    assert photo(john, f) is None

    # Nothing more to do, not even when an address changes.
    put(jane, a, ONE, "2")
    await sync()
    assert len(writes(john)) == 1 and not writes(jane)

    # A copy that is replaced replaces the original.
    put(john, b, THREE)
    await sync()
    assert photo(jane, a) == THREE
    # A late answer with the previous photo changes nothing.
    put(jane, a, ONE)
    await sync()
    assert photo(john, b) == THREE

    # A photo that did not come from here is not replaced.
    put(jane, c, THREE)
    await sync()
    assert photo(john, d) == TWO

    # Removing it affects one side and lasts.
    put(john, b, None)
    await sync()
    put(jane, a, TWO)
    await sync()
    assert photo(john, b) is None and photo(jane, a) == TWO


async def test_both_replaced(googles, sync):
    jane, john = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    put(john, b, ONE)
    await sync()
    assert photo(jane, a) == ONE
    put(jane, a, TWO)
    put(john, b, THREE)
    await sync()
    put(jane, a, ONE + b"x")
    await sync()
    assert photo(john, b) == THREE


@pytest.mark.parametrize(("one", "other"), [(True, False), (False, True)])
async def test_both_have_to_allow_it(googles, sync, one, other):
    jane, john = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    put(jane, a, ONE)
    await sync(one, other)
    assert photo(john, b) is None


async def test_dismissed_failure_and_forget(hass, googles, sync, caplog):
    jane, john = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    c, d = jane.add("Max Muster"), john.add("Max Muster")
    await sync()
    await hass.data[DATA_JOURNAL].async_dismiss([a, b])
    put(jane, a, ONE)
    put(jane, c, ONE)
    john.fail = "updateContactPhoto"
    await sync()
    assert "trying again later" in caplog.text
    john.fail = None
    before = copy.deepcopy(john.people[b])
    await sync()
    assert photo(john, d) == ONE
    assert john.people[b] == before
    photos = hass.data[DATA_PHOTOS]
    assert len(photos._pairs) == 1
    await hass.config_entries.async_remove(sync.entries[1].entry_id)
    await hass.async_block_till_done()
    assert photos._pairs == {}


async def test_runs_by_itself(hass, googles, sync, monkeypatch):
    jane, _ = googles
    a = jane.add("Erika Muster")
    await sync()
    called = []
    monkeypatch.setattr(
        hass.data[DATA_PHOTOS]._debouncer,
        "async_schedule_call",
        lambda: called.append(1),
    )
    put(jane, a, ONE)
    await sync.entries[0].runtime_data.async_refresh()
    assert called
