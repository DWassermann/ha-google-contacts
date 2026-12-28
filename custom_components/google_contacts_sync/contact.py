"""Turn a People API person into the plain contact this integration exposes."""

from __future__ import annotations

import re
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


_GERMAN_SPEAKING = {"de", "at", "ch", "deutschland", "germany", "österreich", "schweiz"}
_GERMAN_STREET = re.compile(
    r"(str\.?|straße|strasse|weg|platz|allee|gasse|ring|damm|ufer|berg|hof|feld)$", re.I
)


def compose(address: dict[str, str]) -> str:
    """Return an address as one line."""
    town = f"{address['postal_code']} {address['city']}".strip()
    parts = (address["street"], address["extended"], town, address["country"])
    return ", ".join(p for p in parts if p)


def parse_address(value: dict[str, Any]) -> dict[str, Any]:
    """Return an address as one line and in parts, which are worked out if Google has none."""
    lines = [p.strip() for p in value["formattedValue"].splitlines() if p.strip()]
    country = value.get("country") or value.get("countryCode") or ""
    street = " ".join(value.get("streetAddress", "").split())
    postal_code, city = value.get("postalCode", ""), value.get("city", "")
    if not (street or postal_code or city):
        rest = []
        for part in (p.strip() for p in ",".join(lines).split(",")):
            if part.casefold() in _GERMAN_SPEAKING:
                country = country or part
            elif not postal_code and (
                match := re.fullmatch(r"(\d{4,5})\s+(\D.*)", part)
            ):
                postal_code, city = match.groups()
            elif not postal_code and (
                match := re.fullmatch(r"(\D.*?)\s+(\d{5})", part)
            ):
                city, postal_code = match.groups()
            elif part:
                rest.append(part)
        if not city and len(rest) > 1:
            city = rest.pop()
        street = ", ".join(rest)
        street = re.sub(r"^(\D+), (\d+\s?[a-zA-Z]?)$", r"\1 \2", street)
    # Some phones write "9 Musterweg", which nobody does in German.
    if (match := re.fullmatch(r"(\d+\s?[a-zA-Z]?)\s+(\D.*)", street)) and (
        country.casefold() in _GERMAN_SPEAKING or _GERMAN_STREET.search(match[2])
    ):
        street = f"{match[2]} {match[1]}"
    parts = {
        "street": street,
        "extended": value.get("extendedAddress", ""),
        "postal_code": postal_code,
        "city": city,
        "country": country,
    }
    # Google puts the town before the postcode if it doesn't know the country.
    german = country.casefold() in _GERMAN_SPEAKING or (
        not country and re.fullmatch(r"\d{5}", postal_code)
    )
    complete = not (value.keys() & {"poBox", "region"})
    in_parts = value.keys() & {"streetAddress", "postalCode", "city"}
    return {
        "value": compose(parts)
        if german and complete and in_parts
        else ", ".join(lines),
        "type": value.get("type", ""),
        **parts,
        # The parts above are not what Google has.
        "loose": street != value.get("streetAddress", "")
        or postal_code != value.get("postalCode", "")
        or city != value.get("city", ""),
    }


def _full_name(name: dict[str, Any]) -> str:
    """Return the name with the first name first.

    Google's own display name follows how the name was typed, so it can be "Doe, Jane".
    """
    parts = [
        " ".join(name[key].split())
        for key in (
            "honorificPrefix",
            "givenName",
            "middleName",
            "familyName",
            "honorificSuffix",
        )
        if name.get(key)
    ]
    return (
        " ".join(p for p in parts if p)
        or name.get("displayName")
        or name.get("unstructuredName", "")
    )


def is_deleted(person: dict[str, Any]) -> bool:
    """Return whether this change says that the contact is gone."""
    return bool(person.get("metadata", {}).get("deleted"))


def previous_ids(person: dict[str, Any]) -> list[str]:
    """Return ids this contact had before, for example before a merge."""
    return person.get("metadata", {}).get("previousResourceNames", [])


def is_iban(field: dict[str, Any]) -> bool:
    """Return whether a custom field holds an IBAN. Google has no field of its own for it."""
    return "iban" in field.get("key", "").casefold() and bool(field.get("value"))


def compact(iban: str) -> str:
    """Return an IBAN without spaces."""
    return "".join(iban.split()).upper()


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
        "name": _full_name(name)
        or organization.get("name")
        or (emails[0]["value"] if emails else "")
        or (phones[0]["value"] if phones else ""),
        # Google keeps a second first name apart. Here it belongs to the first name, so
        # that it can be seen, compared and changed.
        "given_name": " ".join(
            name[k] for k in ("givenName", "middleName") if name.get(k)
        ),
        "family_name": name.get("familyName", ""),
        "nickname": next((v.get("value", "") for v in _own(person, "nicknames")), ""),
        "aliases": [v["value"] for v in _own(person, "nicknames") if v.get("value")],
        "company": organization.get("name", ""),
        "job_title": organization.get("title", ""),
        "emails": emails,
        "phones": phones,
        "links": [
            {"value": v["value"], "type": v.get("type", "")}
            for v in _own(person, "urls")
            if v.get("value")
        ],
        # The type says what the named person is to this contact.
        "relations": [
            {"value": v["person"], "type": v.get("type", "")}
            for v in _own(person, "relations")
            if v.get("person")
        ],
        "addresses": [
            parse_address(v)
            for v in _own(person, "addresses")
            if v.get("formattedValue")
        ],
        "birthday": _birthday(person),
        # Only for people who may change the contact: see without_ibans.
        "ibans": [
            compact(v["value"]) for v in _own(person, "userDefined") if is_iban(v)
        ],
        "note": next((v.get("value", "") for v in _own(person, "biographies")), ""),
        "photo": photo,
        "own_photo": own_photo,
        "labels": [
            m["contactGroupMembership"]["contactGroupResourceName"]
            for m in person.get("memberships", [])
            if m.get("contactGroupMembership", {}).get("contactGroupResourceName")
        ],
    }


def without_ibans(contact: dict[str, Any]) -> dict[str, Any]:
    """Return the contact as everyone may see it."""
    return contact | {"ibans": []}
