"""Test that edits and merges change only what they should."""

from custom_components.google_contacts_sync.changes import (
    difference,
    edited,
    merged,
    restored,
)
from custom_components.google_contacts_sync.contact import parse

from .conftest import person

ANY_GROUP = {
    "contactGroupMembership": {"contactGroupResourceName": "contactGroups/myContacts"}
}


def test_clear_fields():
    one = person(
        1,
        "Erika Muster",
        birthdays=[{"date": {"month": 2, "day": 3}}],
        nicknames=[{"value": "Eri"}, {"value": "Second"}],
    )
    body = edited(one, {"birthday": "", "nickname": ""})
    assert body["birthdays"] == []
    assert body["nicknames"] == [{"value": "Second"}]
    assert edited(one, {"birthday": "1980-02-03"})["birthdays"] == [
        {"date": {"year": 1980, "month": 2, "day": 3}}
    ]
    assert edited(one, {"nickname": "New"})["nicknames"][0] == {"value": "New"}


def test_country_code_goes_with_the_country():
    shown = "Weg 1, 12345 Ort, DE"
    one = person(
        1,
        "Erika Muster",
        addresses=[
            {
                "formattedValue": shown,
                "streetAddress": "Weg 1",
                "postalCode": "12345",
                "city": "Ort",
                "country": "DE",
                "countryCode": "DE",
                "poBox": "77",
            }
        ],
    )
    [address] = edited(
        one,
        {
            "addresses": [
                {
                    "value": "",
                    "original": shown,
                    "street": "Weg 1",
                    "postal_code": "1010",
                    "city": "Wien",
                    "country": "Österreich",
                }
            ]
        },
    )["addresses"]
    assert "countryCode" not in address
    # What the page doesn't show is not lost.
    assert address["poBox"] == "77"


def test_merge_keeps_the_better_of_two():
    one = person(
        1,
        "Erika Muster",
        phoneNumbers=[{"value": "0171 1234567"}],
        emailAddresses=[{"value": "E@example.com"}],
        addresses=[{"formattedValue": "Weg 1, 12345 Ort"}],
        urls=[{"value": "https://example.com/"}],
    )
    two = person(
        2,
        "Erika Muster",
        phoneNumbers=[{"value": "+49 171 1234567", "type": "mobile"}],
        emailAddresses=[{"value": "e@example.com", "type": "home"}],
        addresses=[{"formattedValue": "12345 Ort, Weg 1"}],
        urls=[{"value": "https://example.com"}],
        genders=[{"value": "female"}],
    )
    body = merged([one, two], None)
    assert [p["value"] for p in body["phoneNumbers"]] == ["+49 171 1234567"]
    assert body["emailAddresses"] == [{"value": "E@example.com", "type": "home"}]
    assert len(body["addresses"]) == len(body["urls"]) == 1
    assert body["genders"] == [{"value": "female"}]


def test_restore_never_leaves_a_contact_without_a_group():
    now = person(
        1,
        "Erika Muster",
        memberships=[
            {
                "contactGroupMembership": {
                    "contactGroupResourceName": "contactGroups/work"
                }
            }
        ],
        nicknames=[{"value": "x"}],
    )
    before = person(1, "Erika Muster")
    body = restored(now, before)
    assert body["memberships"] == [ANY_GROUP]
    assert body["nicknames"] == []
    assert difference(now, {}) == {}


def test_aliases():
    one = person(1, "Erika Muster", nicknames=[{"value": "Eri", "type": "DEFAULT"}])
    body = edited(one, {"aliases": ["Rike", " Eri ", "", "Rike"]})
    assert body == {
        "nicknames": [{"value": "Rike"}, {"value": "Eri", "type": "DEFAULT"}]
    }
    assert edited(one, {"aliases": []}) == {"nicknames": []}


IBAN = "DE89370400440532013000"


def test_ibans():
    one = person(
        1,
        "Erika Muster",
        userDefined=[
            {"key": "Size", "value": "42"},
            {"key": "Iban Beispielbank", "value": "de89 3704 0044 0532 0130 00"},
        ],
    )
    assert parse(one)["ibans"] == [IBAN]
    # Other custom fields stay, and so does the name somebody gave the field.
    second = "AT611904300234573201"
    assert edited(one, {"ibans": [IBAN, second]})["userDefined"] == [
        *one["userDefined"],
        {"key": "IBAN", "value": "AT61 1904 3002 3457 3201"},
    ]
    assert edited(one, {"ibans": []})["userDefined"] == one["userDefined"][:1]
    # Merging loses none of them.
    two = person(2, "Erika Muster", userDefined=[{"key": "IBAN", "value": second}])
    assert len(merged([one, two], None)["userDefined"]) == 3
