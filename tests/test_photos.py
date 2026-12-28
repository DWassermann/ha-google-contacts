"""Test that the newer of two photos is suggested, and only copied when asked to."""

from unittest.mock import patch

import pytest

from custom_components.google_contacts_sync.api import ApiError, PeopleApi
from custom_components.google_contacts_sync.const import DOMAIN
from custom_components.google_contacts_sync.photos import DATA_PHOTOS

from .test_writer import Google

ONE, TWO, THREE = b"\xff\xd8one", b"\xff\xd8two", b"\xff\xd8three"


@pytest.fixture
def googles():
    """Two accounts, told apart by their token. Google compresses photos again."""
    fakes = {"token-jane": Google(), "token-john": Google()}
    fakes["token-john"].count = 1000
    state = {"fail": False}

    async def request(api, *args, **kwargs):
        return await fakes[await api._get_token()].request(api, *args, **kwargs)

    async def download(api, url):
        if state["fail"]:
            raise ApiError("no")
        return await fakes["token-jane"].download(api, url)

    async def set_photo(api, contact_id, data):
        google = fakes[await api._get_token()]
        put(google, contact_id, data + b"'")
        return google.touch(google.people[contact_id])

    with (
        patch.object(PeopleApi, "_request", request),
        patch.object(PeopleApi, "async_download_photo", download),
        patch.object(PeopleApi, "async_set_photo", set_photo),
    ):
        yield fakes["token-jane"], fakes["token-john"], state


def put(google, contact_id, photo, query=""):
    google.people[contact_id]["photos"] = (
        [{"url": f"https://photos{query}/{photo.hex()}=s100"}] if photo else []
    )
    google.touch(google.people[contact_id])


def photo(google, contact_id):
    urls = [p["url"] for p in google.people[contact_id].get("photos", [])]
    return bytes.fromhex(urls[0].split("/")[-1].split("=")[0]) if urls else None


@pytest.fixture
def page(hass, hass_ws_client, make_entry, googles):
    """Set up both accounts and return what the page can do."""

    class Page:
        entries = ()
        client = None

        async def sync(self):
            if not self.entries:
                self.entries = make_entry("jane"), make_entry("john")
                await hass.config_entries.async_setup(self.entries[0].entry_id)
                await hass.async_block_till_done()
                self.client = await hass_ws_client(hass)
            for entry in self.entries:
                await entry.runtime_data.async_refresh()
            await hass.data[DATA_PHOTOS].async_run()

        async def send(self, command, **data):
            await self.client.send_json_auto_id({"type": f"{DOMAIN}/{command}", **data})
            answer = await self.client.receive_json()
            assert answer["success"], answer
            return answer["result"]

        async def conflicts(self):
            """Return who is offered which photo, and whether it replaces one."""
            await self.sync()
            return {
                side["contact_id"]: (
                    bytes.fromhex(
                        side["missing"]["photo"].split("/")[-1].split("=")[0]
                    ),
                    side["newer_photo"],
                )
                for found in (await self.send("suggestions"))["accounts"]
                for side in found["sides"]
                if "photo" in side["missing"]
            }

        async def copy(self, to, contact_id, source, from_id):
            await self.send(
                "photo",
                entry_id=self.entries[to].entry_id,
                contact_id=contact_id,
                **{
                    "from": {
                        "entry_id": self.entries[source].entry_id,
                        "contact_id": from_id,
                    }
                },
            )

    return Page()


async def test_newer_photo_wins(freezer, googles, page):
    jane, john, _ = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    put(jane, a, ONE)
    # A photo beats no photo, but nothing is copied without asking.
    assert await page.conflicts() == {b: (ONE, False)}
    assert photo(john, b) is None
    await page.copy(1, b, 0, a)
    assert photo(john, b) == ONE + b"'"
    # The copy looks different to a computer, but is not newer.
    assert await page.conflicts() == {}

    freezer.tick(60)
    put(john, b, TWO)
    assert await page.conflicts() == {a: (TWO, True)}
    # A late answer with the previous photo is not a new photo.
    put(john, b, ONE + b"'")
    assert await page.conflicts() == {}
    put(john, b, TWO, "2")
    assert await page.conflicts() == {a: (TWO, True)}
    # The other one is replaced as well: now that one is newer.
    freezer.tick(60)
    put(jane, a, THREE)
    assert await page.conflicts() == {b: (THREE, True)}

    # Leaving it as it is lasts until there is another photo.
    [found] = (await page.send("suggestions"))["accounts"]
    await page.send("ignore", entry_id=page.entries[1].entry_id, key=found["ignore"])
    assert await page.conflicts() == {}
    freezer.tick(60)
    put(jane, a, TWO + b"x")
    assert await page.conflicts() == {b: (TWO + b"x", True)}
    await page.copy(1, b, 0, a)
    assert await page.conflicts() == {}


async def test_photo_of_the_google_account(googles, page):
    """What the person chose for their account can replace one's own photo."""
    jane, john, _ = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    put(jane, a, ONE)
    put(john, b, TWO)
    john.people[b]["photos"][0]["metadata"] = {
        "primary": True,
        "source": {"type": "PROFILE"},
    }

    async def offers():
        await page.sync()
        found = await page.send("suggestions")
        return (
            {s["contact_id"] for s in found["photos"]},
            [list(x["differs"]) for x in found["accounts"]],
            len(found["identical"]),
        )

    assert not page.entries
    assert await offers() == ({a, b}, [["photo"]], 0)
    assert await page.conflicts() == {}
    await page.copy(0, a, 1, b)
    assert photo(jane, a) == TWO + b"'"
    # Now both show the same, so there is nothing left to suggest.
    assert await offers() == (set(), [], 1)


async def test_age_unknown_at_first(freezer, googles, page):
    jane, john, _ = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    put(jane, a, ONE)
    put(john, b, TWO)
    assert await page.conflicts() == {}
    freezer.tick(60)
    # The same picture under another address is no change.
    put(jane, a, ONE, "2")
    assert await page.conflicts() == {}
    put(jane, a, THREE)
    assert await page.conflicts() == {b: (THREE, True)}


async def test_failure_and_forget(hass, freezer, googles, page):
    jane, john, state = googles
    a, b = jane.add("Erika Muster"), john.add("Erika Muster")
    alone = jane.add("Max Muster")
    put(jane, a, ONE)
    put(jane, alone, ONE)
    put(john, b, TWO)
    await page.sync()
    log = hass.data[DATA_PHOTOS]
    assert set(log._log) == {a, b}
    freezer.tick(60)
    put(jane, a, THREE)
    state["fail"] = True
    assert await page.conflicts() == {}
    assert log._retry
    state["fail"] = False
    before = log.revision
    assert await page.conflicts() == {b: (THREE, True)}
    assert log.revision == before + 1
    jane.people.pop(a)
    await page.entries[0].runtime_data.async_refresh()
    page.entries[0].runtime_data.async_apply({a: None})
    await log.async_run()
    assert set(log._log) == {b}
    await hass.config_entries.async_remove(page.entries[1].entry_id)
    await hass.async_block_till_done()
    assert log._log == {}
