"""Test parsing."""

from custom_components.google_contacts_sync.contact import parse

from .conftest import person


def test_everything():
    profile = {"metadata": {"source": {"type": "PROFILE"}}}
    result = parse(
        person(
            1,
            "Erika Muster",
            emailAddresses=[
                {"value": "second@example.com"},
                {
                    "value": "first@example.com",
                    "type": "home",
                    "metadata": {"primary": True},
                },
                {"value": "profile@example.com", **profile},
            ],
            phoneNumbers=[{"value": "0171 000", "type": "mobile"}],
            addresses=[
                {"formattedValue": "Musterweg 1\n12345 Musterstadt\nDE", "type": "home"}
            ],
            birthdays=[{"date": {"month": 3, "day": 7}}],
            photos=[{"url": "https://example.com/p", **profile}],
            memberships=[
                {
                    "contactGroupMembership": {
                        "contactGroupResourceName": "contactGroups/a"
                    }
                },
                {"domainMembership": {"inViewerDomain": True}},
            ],
        )
    )
    assert [e["value"] for e in result["emails"]] == [
        "first@example.com",
        "second@example.com",
    ]
    assert [{k: a[k] for k in ("value", "type")} for a in result["addresses"]] == [
        {"value": "Musterweg 1, 12345 Musterstadt, DE", "type": "home"}
    ]
    assert result["birthday"] == "--03-07"
    assert result["photo"] == "https://example.com/p"
    assert result["labels"] == ["contactGroups/a"]


def test_little():
    result = parse({"resourceName": "people/c2", "phoneNumbers": [{"value": "112"}]})
    assert result["name"] == "112"
    assert result["birthday"] is None
    year = parse(
        person(
            3,
            "A",
            birthdays=[{"date": {"year": 1989, "month": 12, "day": 28}}],
            photos=[{"url": "x", "default": True}],
        )
    )
    assert year["birthday"] == "1989-12-28"
    assert year["photo"] is None


def address(text, **fields):
    [found] = parse(person(1, "A", addresses=[{"formattedValue": text, **fields}]))[
        "addresses"
    ]
    return found["street"], found["postal_code"], found["city"], found["country"]


def test_address_parts():
    assert address("Weg 1\n12345 Ort\nDE") == ("Weg 1", "12345", "Ort", "DE")
    assert address("64 Beispielstr, Ort 12345") == (
        "Beispielstr 64",
        "12345",
        "Ort",
        "",
    )
    assert address("Beispielweg, 19, Ort, DE") == ("Beispielweg 19", "", "Ort", "DE")
    assert address("10 Main Road, Town") == ("10 Main Road", "", "Town", "")
    assert address("x", streetAddress="Weg\n19", city="Ort")[0] == "Weg 19"
    assert address("x", streetAddress="9 Am Bach", city="Ort", countryCode="DE") == (
        "Am Bach 9",
        "",
        "Ort",
        "DE",
    )


def test_first_name_first():
    name = {
        "displayName": "Muster, Erika",
        "givenName": "Erika ",
        "familyName": "Muster",
    }
    assert parse({"resourceName": "x", "names": [name]})["name"] == "Erika Muster"
    name |= {"honorificPrefix": "Dr.", "middleName": "Maria"}
    assert (
        parse({"resourceName": "x", "names": [name]})["name"]
        == "Dr. Erika Maria Muster"
    )
    assert (
        parse({"resourceName": "x", "names": [{"displayName": "Firma"}]})["name"]
        == "Firma"
    )


def test_second_first_name_belongs_to_the_first_name():
    name = {"givenName": "Erika", "middleName": "Maria", "familyName": "Muster"}
    contact = parse({"resourceName": "x", "names": [name]})
    assert (contact["given_name"], contact["family_name"]) == ("Erika Maria", "Muster")
