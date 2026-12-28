"""Work out what to write to Google. Nothing here talks to Google."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any

from .api import WRITABLE_FIELDS
from .contact import compact, is_iban, parse, parse_address
from .matching import phone_digits, same_phone

# A contact holds only one of each of these.
SINGLE_FIELDS = ("biographies", "birthdays", "genders", "names")
# Google works these out itself.
_OUTPUT_ONLY = {
    "metadata",
    "canonicalForm",
    "formattedType",
    "formattedProtocol",
    "displayName",
    "displayNameLastFirst",
}
_ANY_GROUP = "contactGroups/myContacts"


def _clean(field: str, value: dict[str, Any]) -> dict[str, Any]:
    keep_display_name = field == "emailAddresses"
    value = {
        k: v
        for k, v in value.items()
        if k not in _OUTPUT_ONLY or (k == "displayName" and keep_display_name)
    }
    if field == "names" and (value.get("givenName") or value.get("familyName")):
        value.pop("unstructuredName", None)
    if field == "birthdays" and value.get("date"):
        value.pop("text", None)
    return value


def contents(person: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Return everything saved on a contact, ready to be written."""
    result: dict[str, list[dict[str, Any]]] = {}
    for field in WRITABLE_FIELDS:
        values = [
            _clean(field, v)
            for v in sorted(
                person.get(field, []),
                key=lambda v: not v.get("metadata", {}).get("primary", False),
            )
            if v.get("metadata", {}).get("source", {}).get("type", "CONTACT")
            == "CONTACT"
            and (field != "memberships" or "contactGroupMembership" in v)
        ]
        if values:
            result[field] = values
    return result


def _birthday(value: str) -> list[dict[str, Any]]:
    if not value:
        return []
    date = {"month": int(value[-5:-3]), "day": int(value[-2:])}
    if not value.startswith("-"):
        date["year"] = int(value[:4])
    return [{"date": date}]


_ADDRESS_PARTS = {
    "street": "streetAddress",
    "extended": "extendedAddress",
    "postal_code": "postalCode",
    "city": "city",
    "country": "country",
}


def _new_address(
    item: dict[str, Any],
    rest: list[dict[str, Any]],
    shown: Callable[[dict[str, Any]], str],
) -> dict[str, Any]:
    """Return an address made of parts. Google writes the full text itself."""
    before = next(
        (v for v in rest if item.get("original") and shown(v) == item["original"]), None
    )
    value: dict[str, Any] = {}
    if before:
        rest.remove(before)
        # A post office box or a region isn't shown for editing, but stays.
        value = {k: v for k, v in before.items() if k != "formattedValue"}
        if item.get("country", "") not in (
            value.get("country"),
            value.get("countryCode"),
        ):
            value.pop("countryCode", None)
    for part, field in _ADDRESS_PARTS.items():
        value.pop(field, None)
        if text := item.get(part, "").strip():
            value[field] = text
    return value


def edited(person: dict[str, Any], changes: dict[str, Any]) -> dict[str, Any]:
    """Return only the fields that the changes touch, keeping all other details in them."""
    old = contents(person)
    body: dict[str, Any] = {}

    if "given_name" in changes or "family_name" in changes:
        name = dict(next(iter(old.get("names", [])), {}))
        name.pop("unstructuredName", None)
        for key, field in (("given_name", "givenName"), ("family_name", "familyName")):
            if key in changes:
                name.pop(field, None)
                if key == "given_name":
                    # It is part of what is shown and entered as the first name.
                    name.pop("middleName", None)
                if changes[key]:
                    name[field] = changes[key]
        body["names"] = [name] if name else []
    if "company" in changes or "job_title" in changes:
        first, *more = old.get("organizations") or [{}]
        first = dict(first)
        for key, field in (("company", "name"), ("job_title", "title")):
            if key in changes:
                first.pop(field, None)
                if changes[key]:
                    first[field] = changes[key]
        keep = any(k != "type" for k in first)
        body["organizations"] = [*([first] if keep else []), *more]
    if "nickname" in changes:
        more = old.get("nicknames", [])[1:]
        body["nicknames"] = [
            *([{"value": changes["nickname"]}] if changes["nickname"] else []),
            *more,
        ]
    if "aliases" in changes:
        before = {n.get("value"): n for n in old.get("nicknames", [])}
        body["nicknames"] = [
            before.get(alias, {"value": alias})
            for alias in dict.fromkeys(a.strip() for a in changes["aliases"])
            if alias
        ]
    if "ibans" in changes:
        fields = old.get("userDefined", [])
        before = {compact(f["value"]): f for f in fields if is_iban(f)}
        body["userDefined"] = [f for f in fields if not is_iban(f)] + [
            before.get(iban)
            or {
                "key": "IBAN",
                "value": " ".join(re.findall(".{1,4}", iban)),
            }
            for iban in dict.fromkeys(compact(i) for i in changes["ibans"])
        ]
    if "note" in changes:
        body["biographies"] = (
            [{"value": changes["note"], "contentType": "TEXT_PLAIN"}]
            if changes["note"]
            else []
        )
    if "birthday" in changes:
        body["birthdays"] = _birthday(changes["birthday"])

    def shown(value: dict[str, Any]) -> str:
        """Return a value the way the page shows it."""
        if "formattedValue" in value:
            return parse_address(value)["value"]
        text = value.get("value") or value.get("person") or ""
        return ", ".join(p.strip() for p in text.splitlines() if p.strip())

    for key, field in (
        ("emails", "emailAddresses"),
        ("phones", "phoneNumbers"),
        ("addresses", "addresses"),
        ("links", "urls"),
        ("relations", "relations"),
    ):
        if key not in changes:
            continue
        rest = list(old.get(field, []))
        body[field] = []
        for item in changes[key]:
            text = item["value"].strip()
            if not text and not any(
                item.get(part, "").strip() for part in _ADDRESS_PARTS
            ):
                continue
            match = next((v for v in rest if shown(v) == text), None)
            if match:
                rest.remove(match)
                value = dict(match)
            elif any(item.get(part, "").strip() for part in _ADDRESS_PARTS):
                value = _new_address(item, rest, shown)
            else:
                key_of_text = {"addresses": "formattedValue", "relations": "person"}
                value = {key_of_text.get(field, "value"): text}
            value.pop("type", None)
            if item.get("type"):
                value["type"] = item["type"]
            body[field].append(value)
    return body


def _same(field: str) -> Callable[[dict[str, Any], dict[str, Any]], bool]:
    def key(value: dict[str, Any]) -> str:
        if field in ("emailAddresses", "nicknames", "urls"):
            return value.get("value", "").strip().rstrip("/").casefold()
        if field == "addresses":
            text = value.get("formattedValue", "")
            return "".join(sorted(c for c in text.casefold() if c.isalnum()))
        if field == "organizations":
            return json.dumps(
                [value.get(k, "").casefold() for k in ("name", "title", "department")]
            )
        return json.dumps(
            {k: v for k, v in value.items() if k != "type"}, sort_keys=True
        )

    if field == "phoneNumbers":
        return lambda a, b: (
            a.get("value") == b.get("value")
            or same_phone(a.get("value", ""), b.get("value", ""))
        )
    return lambda a, b: key(a) == key(b)


def _fuller_phone(one: dict[str, Any], two: dict[str, Any]) -> dict[str, Any]:
    """Of two spellings of a number, prefer the one with the country code."""
    if len(phone_digits(two["value"])) > len(phone_digits(one["value"])):
        return one | {"value": two["value"]}
    return one


def _joined_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Put a job title without a company onto the company without a job title."""
    result = [dict(j) for j in jobs]
    for job in jobs:
        if job.get("name") or not job.get("title"):
            continue
        for other in result:
            if other.get("name") and not other.get("title"):
                other["title"] = job["title"]
                result.remove(job)
                break
    return result


def merged(people: list[dict[str, Any]], name_from: str | None) -> dict[str, Any]:
    """Return everything that people hold together. The first one is the one to keep."""
    parts = {p["resourceName"]: contents(p) for p in people}
    order = list(parts.values())
    body: dict[str, Any] = {}
    for field in WRITABLE_FIELDS:
        if field in SINGLE_FIELDS:
            continue
        same = _same(field)
        values: list[dict[str, Any]] = []
        for value in (v for part in order for v in part.get(field, [])):
            at = next((i for i, v in enumerate(values) if same(v, value)), None)
            if at is None:
                values.append(value)
            elif field == "phoneNumbers":
                values[at] = _fuller_phone(values[at], value)
            elif value.get("type") and not values[at].get("type"):
                values[at] = values[at] | {"type": value["type"]}
        if field == "organizations":
            values = _joined_jobs(values)
        if values:
            body[field] = values

    names = [p["names"] for p in order if p.get("names")]
    if name_from in parts and parts[name_from].get("names"):
        body["names"] = parts[name_from]["names"][:1]
    elif names:
        body["names"] = names[0][:1]
    if genders := next((p["genders"] for p in order if p.get("genders")), None):
        body["genders"] = genders[:1]
    birthdays = [p["birthdays"][0] for p in order if p.get("birthdays")]
    if birthdays:
        body["birthdays"] = [
            next((b for b in birthdays if b.get("date", {}).get("year")), birthdays[0])
        ]
    notes = list(
        dict.fromkeys(
            n["value"].strip()
            for p in order
            for n in p.get("biographies", [])
            if n.get("value", "").strip()
        )
    )
    if notes:
        body["biographies"] = [
            {"value": "\n\n".join(notes), "contentType": "TEXT_PLAIN"}
        ]
    return body


def difference(person: dict[str, Any], body: dict[str, Any]) -> dict[str, Any]:
    """Return only the fields of body that differ from what person holds."""
    old = contents(person)
    return {f: v for f, v in body.items() if v != old.get(f, [])}


def restored(person: dict[str, Any], before: dict[str, Any]) -> dict[str, Any]:
    """Return what to write so that person holds again what it held before."""
    old = contents(before)
    body = difference(person, {f: old.get(f, []) for f in WRITABLE_FIELDS})
    if "memberships" in body and not body["memberships"]:
        body["memberships"] = [
            {"contactGroupMembership": {"contactGroupResourceName": _ANY_GROUP}}
        ]
    return body


def preview(person: dict[str, Any], body: dict[str, Any]) -> dict[str, Any]:
    """Return how the contact will look."""
    return parse({k: v for k, v in person.items() if k not in WRITABLE_FIELDS} | body)


def shown_addresses(values: list[dict[str, Any]]) -> list[str]:
    """Return addresses the way the page shows them."""
    return [parse_address(v)["value"] for v in values if v.get("formattedValue")]


def shown_values(person: dict[str, Any]) -> dict[str, list[str]]:
    """Return what a clean-up can change, to see later whether it was changed again."""
    saved = contents(person)
    return {
        "addresses": shown_addresses(saved.get("addresses", [])),
        "phoneNumbers": [v.get("value", "") for v in saved.get("phoneNumbers", [])],
        "relations": [
            f"{v.get('type', '')}:{v.get('person', '')}"
            for v in saved.get("relations", [])
        ],
    }


def normalized(person: dict[str, Any], items: list[dict[str, str]]) -> dict[str, Any]:
    """Return addresses and numbers spelled differently, and added relationships."""
    saved = contents(person)
    phones = {i["original"]: i["phone"] for i in items if "phone" in i}
    todo = {i["original"]: i for i in items if "street" in i}
    body: dict[str, Any] = {}
    if any(v.get("value") in phones for v in saved.get("phoneNumbers", [])):
        numbers: dict[str, dict[str, Any]] = {}
        body["phoneNumbers"] = []
        for v in saved["phoneNumbers"]:
            number = v | {"value": phones.get(v.get("value"), v.get("value"))}
            if first := numbers.get(number["value"]):
                # Once is enough, but keep the label if only this one has it.
                if not first.get("type") and number.get("type"):
                    first["type"] = number["type"]
                continue
            if number["value"] in phones.values():
                numbers[number["value"]] = number
            body["phoneNumbers"].append(number)
    if kin := [i for i in items if "relation" in i]:
        new = {(i["original"], i["was"]): i["relation"] for i in kin if "was" in i}
        body["relations"] = [
            v | {"type": new.get((v.get("person"), v.get("type")), v.get("type", ""))}
            for v in saved.get("relations", [])
        ] + [
            {"person": i["original"], "type": i["relation"]}
            for i in kin
            if "was" not in i
        ]
    result, found = [], False
    for value in saved.get("addresses", []):
        before = parse_address(value) if value.get("formattedValue") else None
        item = todo.pop(before["value"], None) if before else None
        if item:
            found = True
            value = {k: v for k, v in value.items() if k != "formattedValue"}
            if before["country"] and not (value.keys() & {"country", "countryCode"}):
                value["country"] = before["country"]
            for part in ("street", "postal_code", "city"):
                value.pop(_ADDRESS_PARTS[part], None)
                if text := item[part].strip():
                    value[_ADDRESS_PARTS[part]] = text
        result.append(value)
    if found:
        body["addresses"] = result
    return body
