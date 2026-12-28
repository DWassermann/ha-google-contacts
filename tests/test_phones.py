"""Test spelling phone numbers the same way."""

import re

import pytest

from custom_components.google_contacts_sync import writer as writer_module
from custom_components.google_contacts_sync.phones import tidy

from .test_writer import google, ws  # noqa: F401


@pytest.mark.parametrize(
    ("phone", "expected"),
    [
        ("0171 1234567", "+49 171 1234567"),
        ("+4916-099-123456", "+49 160 99123456"),
        ("0049 (0)1522/1234567", "+49 1522 1234567"),
        ("+49 (0) 89 123456", "+49 89 123456"),
        ("+490891234567", "+49 89 1234567"),
        ("08331-123456", "+49 8331 123456"),
        ("0821 1234567", "+49 821 1234567"),
        # In the east, area codes have four or five digits.
        ("033203 123456", "+49 33203123456"),
        ("0800 1234567", "+49 800 1234567"),
        ("+49 7121 1234567", "+49 7121 1234567"),
        # Copied from somewhere, with invisible marks
        ("\u202a+49 176 12345678\u202c", "+49 176 12345678"),
        ("015112345678,", "+49 151 12345678"),
        ("00 43 677 12345678", "+43 677 12345678"),
        # Not certain, so left alone
        ("110", "110"),
        ("3311", "3311"),
        ("*100#", "*100#"),
        ("8331123456", "8331123456"),
        ("0171 1234567 ext. 5", "0171 1234567 ext. 5"),
        # Other countries
        ("0043 664 1234567", "+43 664 1234567"),
        ("+41791234567", "+41 791234567"),
        ("001 212 5550100", "+1 212 5550100"),
        ("+1 (212) 555-0100", "+1 (212) 555-0100"),
    ],
)
def test_spelling(phone, expected):
    assert tidy(phone, "DE") == expected
    assert tidy(expected, "DE") == expected
    # It is still the same number.
    assert re.sub(r"\D", "", phone)[-6:] == re.sub(r"\D", "", expected)[-6:]


def test_home_matters():
    assert tidy("0664 1234567", "AT") == "+43 6641234567"
    # Without a country, or where a leading 0 belongs to the number
    assert tidy("0171 1234567", None) == "0171 1234567"
    assert tidy("06 12345678", "IT") == "06 12345678"


async def test_apply_and_undo(hass, ws, google, monkeypatch):  # noqa: F811
    monkeypatch.setattr(writer_module, "WRITE_PAUSE", 0)
    hass.config.country = "DE"
    numbers = [
        {"value": "0171 1234567", "type": "mobile"},
        {"value": "+49 89 123456", "type": "work"},
    ]
    one = google.add("Erika Muster", phoneNumbers=numbers)
    two = google.add("Max Muster", phoneNumbers=[{"value": "0171 7654321"}])
    await ws("suggestions")
    await ws.entry.runtime_data.async_refresh()
    [found] = (await ws("suggestions"))["phones"]
    assert [i["text"] for i in found["items"]] == [
        "+49 171 1234567",
        "+49 171 7654321",
    ]
    result = await ws("address_apply", batch="b" * 32, items=found["items"])
    assert result == {"done": 2, "skipped": 0}
    assert google.people[one]["phoneNumbers"][0]["value"] == "+49 171 1234567"
    assert google.people[one]["phoneNumbers"][0]["type"] == "mobile"
    assert google.people[one]["phoneNumbers"][1]["value"] == "+49 89 123456"

    google.people[two]["phoneNumbers"] = [{"value": "+49 171 1111111"}]
    google.touch(google.people[two])
    result = await ws("suggestions")
    assert result["phones"] == []
    [undo] = result["undo"]
    assert undo["action"] == "phones"
    await ws("undo", backup_id=undo["id"])
    assert google.people[one]["phoneNumbers"][0]["value"] == "0171 1234567"
    # Changed again since, so it stays.
    assert google.people[two]["phoneNumbers"][0]["value"] == "+49 171 1111111"

    [found] = (await ws("suggestions"))["phones"]
    await ws("address_ignore", keys=[i["key"] for i in found["items"]])
    assert (await ws("suggestions"))["phones"] == []


async def test_a_number_that_is_there_twice(hass, ws, google, monkeypatch):  # noqa: F811
    monkeypatch.setattr(writer_module, "WRITE_PAUSE", 0)
    hass.config.country = "DE"
    numbers = [
        {"value": "+49 171 1234567"},
        {"value": "+49 89 123456", "type": "work"},
        {"value": "0171 1234567", "type": "mobile"},
        {"value": "+49 171 1234567", "type": "home"},
    ]
    one = google.add("Erika Muster", phoneNumbers=numbers)
    [found] = (await ws("suggestions"))["phones"]
    assert [i["twice"] for i in found["items"]] == [True, True]
    assert len({i["key"] for i in found["items"]}) == 2
    result = await ws("address_apply", batch="d" * 32, items=found["items"])
    assert result == {"done": 1, "skipped": 0}
    assert [
        (p["value"], p.get("type")) for p in google.people[one]["phoneNumbers"]
    ] == [("+49 171 1234567", "mobile"), ("+49 89 123456", "work")]
    result = await ws("suggestions")
    assert result["phones"] == []
    await ws("undo", backup_id=result["undo"][0]["id"])
    assert len(google.people[one]["phoneNumbers"]) == 4
