"""Turn a People API person into the plain contact this integration exposes."""

from __future__ import annotations

from typing import Any


def _own(person: dict[str, Any], field: str) -> list[dict[str, Any]]:
    """Return a field's values, the primary one first.

    Google mixes in values from the other person's own profile. Only what is saved on the
    contact itself counts, except for photos, where the profile picture is a fallback.
    """
    values = [
        v
        for v in person.get(field, [])
        if field == "photos"
        or v.get("metadata", {}).get("source", {}).get("type", "CONTACT") == "CONTACT"
    ]
    return sorted(values, key=lambda v: not v.get("metadata", {}).get("primary", False))


def _birthday(person: dict[str, Any]) -> str | None:
    """Return YYYY-MM-DD, or --MM-DD without a year."""
    for value in _own(person, "birthdays"):
        date = value.get("date", {})
        if date.get("month") and date.get("day"):
            year = f"{date['year']:04d}" if date.get("year") else "-"
            return f"{year}-{date['month']:02d}-{date['day']:02d}"
    return None


def _photo(person: dict[str, Any]) -> tuple[str | None, bool]:
    """Return the photo, and whether it is saved on the contact itself."""
    photos = [
        (v["url"], v.get("metadata", {}).get("source", {}).get("type") == "CONTACT")
        for v in _own(person, "photos")
        if v.get("url") and not v.get("default")
    ]
    return next((p for p in photos if p[1]), photos[0] if photos else (None, False))


def updated(person: dict[str, Any]) -> str:
    """Return when the contact was last changed at Google."""
    return next(
        (
            s.get("updateTime", "")
            for s in person.get("metadata", {}).get("sources", [])
            if s.get("type") == "CONTACT"
        ),
        "",
    )


def is_deleted(person: dict[str, Any]) -> bool:
    """Return whether this change says that the contact is gone."""
    return bool(person.get("metadata", {}).get("deleted"))


def previous_ids(person: dict[str, Any]) -> list[str]:
    """Return ids this contact had before, for example before a merge."""
    return person.get("metadata", {}).get("previousResourceNames", [])


def parse(person: dict[str, Any]) -> dict[str, Any]:
    """Return the contact."""
    name = next(iter(_own(person, "names")), {})
    organization = next(iter(_own(person, "organizations")), {})
    emails = [
        {"value": v["value"], "type": v.get("type", "")}
        for v in _own(person, "emailAddresses")
        if v.get("value")
    ]
    phones = [
        {"value": v["value"], "type": v.get("type", "")}
        for v in _own(person, "phoneNumbers")
        if v.get("value")
    ]
    photo, own_photo = _photo(person)
    return {
        "id": person["resourceName"],
        "updated": updated(person),
        "name": name.get("displayName")
        or organization.get("name")
        or (emails[0]["value"] if emails else "")
        or (phones[0]["value"] if phones else ""),
        "given_name": name.get("givenName", ""),
        "family_name": name.get("familyName", ""),
        "nickname": next((v.get("value", "") for v in _own(person, "nicknames")), ""),
        "company": organization.get("name", ""),
        "job_title": organization.get("title", ""),
        "emails": emails,
        "phones": phones,
        "addresses": [
            {
                "value": ", ".join(
                    line.strip()
                    for line in v["formattedValue"].splitlines()
                    if line.strip()
                ),
                "type": v.get("type", ""),
            }
            for v in _own(person, "addresses")
            if v.get("formattedValue")
        ],
        "birthday": _birthday(person),
        "note": next((v.get("value", "") for v in _own(person, "biographies")), ""),
        "photo": photo,
        "own_photo": own_photo,
        "labels": [
            m["contactGroupMembership"]["contactGroupResourceName"]
            for m in person.get("memberships", [])
            if m.get("contactGroupMembership", {}).get("contactGroupResourceName")
        ],
    }
