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
    assert result["addresses"] == [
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
