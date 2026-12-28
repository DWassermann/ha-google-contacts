"""Test suggesting, spelling and completing addresses."""

import pytest

from custom_components.google_contacts_sync import addresses as module
from custom_components.google_contacts_sync import writer as writer_module
from custom_components.google_contacts_sync.addresses import (
    URL,
    AddressSearch,
    proposals,
    tidy,
)
from custom_components.google_contacts_sync.contact import parse, parse_address
from custom_components.google_contacts_sync.geocode import USER_AGENT

from .conftest import person
from .test_writer import Google, google, ws  # noqa: F401


@pytest.fixture(autouse=True)
def fast(hass, monkeypatch):
    hass.config.country = "DE"
    monkeypatch.setattr(module, "PAUSE", 0)
    monkeypatch.setattr(writer_module, "WRITE_PAUSE", 0)


def raw(street="", postcode="", city="", **more):
    town = f"{postcode} {city}".strip()
    value = {
        "formattedValue": "\n".join(p for p in (street, town) if p),
        "streetAddress": street,
        "postalCode": postcode,
        "city": city,
        **more,
    }
    return {k: v for k, v in value.items() if v}


def feature(**properties):
    return {
        "properties": {
            "type": "house",
            "countrycode": "DE",
            "country": "Deutschland",
            **properties,
        }
    }


@pytest.mark.parametrize(
    ("street", "city", "country", "expected"),
    [
        ("Musterstr. 5", "memmingen", "", ("Musterstraße 5", "Memmingen")),
        (
            "Musterstr.5 A",
            "BAD WÖRISHOFEN",
            "DE",
            ("Musterstraße 5a", "Bad Wörishofen"),
        ),
        ("Münchner Str. 12b", "Ulm", "", ("Münchner Straße 12b", "Ulm")),
        ("Hauptstr 3", "Ulm", "", ("Hauptstraße 3", "Ulm")),
        ("Marktpl. 1", "Ulm", "", ("Marktplatz 1", "Ulm")),
        ("Beispielstraße12", "Ulm", "", ("Beispielstraße 12", "Ulm")),
        (
            "Bahnhofstrasse 7",
            "neustadt an der donau",
            "",
            ("Bahnhofstraße 7", "Neustadt an der Donau"),
        ),
        # Swiss German has no ß.
        ("Bahnhofstr. 7", "Zürich", "CH", ("Bahnhofstrasse 7", "Zürich")),
        # Other languages are none of our business.
        ("5 Main Str.", "New York", "US", ("5 Main Str.", "New York")),
        ("Kirchstraße 4-6", "Ulm", "", ("Kirchstraße 4-6", "Ulm")),
        ("Straße des Friedens 4", "Ulm", "", ("Straße des Friedens 4", "Ulm")),
    ],
)
def test_spelling(street, city, country, expected):
    address = {
        "street": street,
        "extended": "",
        "postal_code": "",
        "city": city,
        "country": country,
    }
    result = tidy(address, "DE")
    assert (result["street"], result["city"]) == expected
    # Tidying up twice changes nothing.
    assert tidy(result, "DE") == result


def test_proposals():
    people = [
        parse(person(1, "Good", addresses=[raw("Musterstraße 5", "12345", "Ort")])),
        parse(person(2, "No postcode", addresses=[raw("Musterstr. 5", "", "ort")])),
        parse(person(3, "Unknown", addresses=[raw("Beispielweg 1", "", "Ort")])),
        parse(person(4, "Text", addresses=[{"formattedValue": "9 Weg, Ort 12345"}])),
        parse(person(5, "Town only", addresses=[raw("", "", "Ort")])),
    ]
    items, incomplete = proposals(people, people, "DE", set())
    assert [(i["contact_id"], i["original"], i["text"]) for i in items] == [
        ("people/c2", "Musterstr. 5, ort", "Musterstraße 5, 12345 Ort"),
        ("people/c4", "9 Weg, Ort 12345", "Weg 9, 12345 Ort"),
    ]
    assert [c["name"] for c, _, _ in incomplete] == ["Unknown"]
    left, _ = proposals(people, people, "DE", {i["key"] for i in items})
    assert left == []


def test_ambiguous_postcode_is_not_guessed():
    people = [
        parse(person(1, "One", addresses=[raw("Musterstraße 5", "12345", "Ort")])),
        parse(person(2, "Two", addresses=[raw("Musterstraße 5", "54321", "Ort")])),
        parse(person(3, "Three", addresses=[raw("Musterstraße 5", "", "Ort")])),
    ]
    assert proposals(people, people, "DE", set())[0] == []


async def test_search(hass, aioclient_mock):
    hass.config.country = "DE"
    hass.config.latitude, hass.config.longitude = 47.98765, 10.12345
    aioclient_mock.get(
        URL,
        json={
            "features": [
                feature(
                    street="Musterweg", housenumber="5", postcode="12345", city="Ort"
                ),
                feature(
                    street="Musterweg", housenumber="5", postcode="12345", city="Ort"
                ),
                feature(
                    type="street", name="Musterweg", postcode="54321", district="Dorf"
                ),
                feature(
                    type="street",
                    name="Main Street",
                    city="Town",
                    countrycode="US",
                    country="United States",
                ),
                feature(name="A shop without a street", city="Ort"),
            ]
        },
    )
    search = AddressSearch(hass)
    found = await search.async_search(" Musterweg  5 a Ort")
    assert [(a["street"], a["city"], a["abroad"]) for a in found] == [
        ("Musterweg 5", "Ort", False),
        ("Musterweg 5 a", "Dorf", False),
        ("5 a Main Street", "Town", True),
    ]
    _, url, _, headers = aioclient_mock.mock_calls[0]
    # Only roughly where this home is
    assert (url.query["lat"], url.query["lon"]) == ("48.0", "10.1")
    assert headers["User-Agent"] == USER_AGENT
    await search.async_search("musterweg 5 a ort")
    assert aioclient_mock.call_count == 1


async def test_only_the_latest_question_is_asked(hass, aioclient_mock):
    aioclient_mock.get(URL, json={"features": []})
    search = AddressSearch(hass)
    async with search._lock:
        tasks = [
            hass.async_create_task(search.async_search(q, "me"))
            for q in ("Must", "Muster", "Musterweg")
        ]
        await __import__("asyncio").sleep(0)
    for task in tasks:
        assert await task == []
    assert aioclient_mock.call_count == 1
    assert aioclient_mock.mock_calls[0][1].query["q"] == "Musterweg"


async def test_online_only_if_allowed(hass, ws, google, aioclient_mock):  # noqa: F811
    google.add("Erika Muster", addresses=[raw("Musterstr. 5", "", "Ort")])
    await ws("suggestions")
    await ws.entry.runtime_data.async_refresh()
    assert await ws("address_search", query="Musterstraße") == "failed"
    assert await ws("address_complete") == "failed"
    aioclient_mock.clear_requests()
    assert aioclient_mock.call_count == 0

    hass.config_entries.async_update_entry(ws.entry, options={"address_search": True})
    await hass.async_block_till_done()
    aioclient_mock.get(
        URL,
        json={
            "features": [
                feature(
                    street="Musterstraße", housenumber="5", postcode="12345", city="Ort"
                )
            ]
        },
    )
    assert (await ws("address_search", query="Musterstraße 5"))[0]["city"] == "Ort"
    [found] = await ws("address_complete")
    assert found["text"] == "Musterstraße 5, 12345 Ort"
    aioclient_mock.clear_requests()
    aioclient_mock.get(URL, status=503)
    assert await ws("address_search", query="Something else") == "failed"


async def test_apply_and_undo(hass, ws, google):  # noqa: F811
    ids = [
        google.add(
            f"Person {n}",
            addresses=[raw(f"Musterstr. {n}", "12345", "ort", poBox="7", type="home")],
        )
        for n in range(1, 5)
    ]
    before = {i: google.people[i]["addresses"] for i in ids}
    await ws("suggestions")
    await ws.entry.runtime_data.async_refresh()
    [found] = (await ws("suggestions"))["addresses"]
    assert len(found["items"]) == 4
    # Someone changes one of them meanwhile.
    google.touch(google.people[ids[3]])
    batch = "a" * 32
    results = [
        await ws("address_apply", batch=batch, items=found["items"][i : i + 2])
        for i in (0, 2)
    ]
    assert results == [{"done": 2, "skipped": 0}, {"done": 1, "skipped": 1}]
    [address] = google.people[ids[0]]["addresses"]
    assert address["streetAddress"] == "Musterstraße 1"
    assert (address["city"], address["poBox"], address["type"]) == ("Ort", "7", "home")
    assert google.people[ids[3]]["addresses"] == before[ids[3]]

    # One undo for all, except what was changed again.
    google.people[ids[1]]["addresses"] = [raw("Neuer Weg 1", "12345", "Ort")]
    google.touch(google.people[ids[1]])
    [undo] = (await ws("suggestions"))["undo"]
    assert undo["action"] == "addresses"
    assert undo["names"] == ["Person 1", "Person 2", "Person 3"]
    await ws("undo", backup_id=undo["id"])
    for i in (0, 2):
        assert (
            google.people[ids[i]]["addresses"][0]["streetAddress"]
            == (before[ids[i]][0]["streetAddress"])
        )
    assert google.people[ids[1]]["addresses"][0]["streetAddress"] == "Neuer Weg 1"
    assert (await ws("suggestions"))["undo"] == []


async def test_ignore(hass, ws, google):  # noqa: F811
    google.add("Erika Muster", addresses=[raw("Musterstr. 5", "12345", "Ort")])
    await ws("suggestions")
    await ws.entry.runtime_data.async_refresh()
    [found] = (await ws("suggestions"))["addresses"]
    assert await ws("address_ignore", keys=[found["items"][0]["key"]]) is None
    assert (await ws("suggestions"))["addresses"] == []
    foreign = f"adr:people/x:{'0' * 16}"
    assert await ws("address_ignore", keys=[foreign]) == "failed"


def test_town_after_postcode():
    """Google writes "Town 12345" when it has no country."""
    value = raw("Fichtenweg 4", "12345", "Ort") | {
        "formattedValue": "Fichtenweg 4\nOrt 12345\nDE",
        "countryCode": "DE",
    }
    address = parse_address(value)
    assert address["value"] == "Fichtenweg 4, 12345 Ort, DE"
    # What isn't shown in parts must not disappear.
    address = parse_address(value | {"poBox": "7"})
    assert address["value"] == "Fichtenweg 4, Ort 12345, DE"


async def test_undo_of_version_0_10(hass, ws, google):  # noqa: F811
    contact_id = google.add("Erika", addresses=[raw("Musterstraße 1", "12345", "Ort")])
    await ws("suggestions")
    journal = hass.data[writer_module.DATA_JOURNAL]
    journal.backups = [
        {
            "id": "old",
            "entry_id": ws.entry.entry_id,
            "time": "2026-12-28T06:00:00+00:00",
            "action": "addresses",
            "names": ["Erika"],
            "kept": None,
            "deleted": [],
            "photos": {},
            "people": [
                {
                    "id": contact_id,
                    "before": [raw("Musterstr. 1", "12345", "Ort")],
                    "after": ["Musterstraße 1, 12345 Ort"],
                }
            ],
        }
    ]
    assert await ws("undo", backup_id="old") is None
    [address] = google.people[contact_id]["addresses"]
    assert address["streetAddress"] == "Musterstr. 1"
