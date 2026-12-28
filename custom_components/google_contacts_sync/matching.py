"""Find contacts that are probably the same person."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from collections.abc import Collection, Iterable
from difflib import SequenceMatcher
from itertools import combinations
from typing import Any

from .nicknames import same_first_name

_UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})
_TITLES = {"dr", "prof", "dipl", "ing", "med", "mr", "mrs", "ms", "herr", "frau"}
# A number or address shared by more contacts than this is a switchboard, not a person.
MAX_SHARED = 6
MAX_GROUP = 5
SURE, LIKELY = 2, 1
# Nothing but the same phone number, so perhaps a family with one number
SAME_NUMBER = 0.5


def name_words(name: str) -> frozenset[str]:
    """Return a name's words so that spelling variants compare equal."""
    text = unicodedata.normalize("NFC", name).casefold().translate(_UMLAUTS)
    text = "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )
    return frozenset(w for w in re.findall(r"[^\W_]+", text) if w not in _TITLES)


def phone_digits(phone: str) -> str:
    """Return the digits without trunk zeros."""
    return re.sub(r"\D", "", phone.replace("(0)", "")).lstrip("0")


def same_phone(one: str, two: str) -> bool:
    """Compare numbers with and without a country code."""
    short, long = sorted((phone_digits(one), phone_digits(two)), key=len)
    return len(short) >= 7 and long.endswith(short) and len(long) - len(short) <= 3


def _person_words(contact: dict[str, Any]) -> frozenset[str]:
    """Return the name's words, or nothing if the contact has no real name."""
    return name_words(f"{contact['given_name']} {contact['family_name']}")


def _full_names(contact: dict[str, Any]) -> set[frozenset[str]]:
    """Return every full name the person goes by, such as "Bill Doe" for William Doe."""
    names = {
        _person_words(contact),
        *(name_words(alias) for alias in contact["aliases"]),
        *(name_words(f"{a} {contact['family_name']}") for a in contact["aliases"]),
    }
    return {name for name in names if len(name) > 1}


def _short_names(contact: dict[str, Any]) -> set[frozenset[str]]:
    """Return the name without second first names, such as "John Doe" for John Paul Doe."""
    given = contact["given_name"].split()
    if len(given) < 2 or not contact["family_name"]:
        return set()
    name = name_words(f"{given[0]} {contact['family_name']}")
    return {name} if len(name) > 1 else set()


def _different_birthdays(one: dict[str, Any], two: dict[str, Any]) -> bool:
    if not one["birthday"] or not two["birthday"]:
        return False
    years = {b[:4] for b in (one["birthday"], two["birthday"]) if b[0] != "-"}
    return one["birthday"][-5:] != two["birthday"][-5:] or len(years) > 1


def compare(one: dict[str, Any], two: dict[str, Any]) -> tuple[int, list[str]]:
    """Return how sure it is that both are the same person, and why."""
    if _different_birthdays(one, two):
        return 0, []
    reasons = []
    if any(
        same_phone(a["value"], b["value"]) for a in one["phones"] for b in two["phones"]
    ):
        reasons.append("phone")
    if {e["value"].casefold() for e in one["emails"]} & {
        e["value"].casefold() for e in two["emails"]
    }:
        reasons.append("email")
    if one["birthday"] and two["birthday"]:
        reasons.append("birthday")

    first, second = _person_words(one), _person_words(two)
    shared = "phone" in reasons or "email" in reasons
    names, others = _full_names(one), _full_names(two)
    # One of them may lack the second first name, but two different ones don't match.
    full = bool(
        names & others or names & _short_names(two) or _short_names(one) & others
    )
    if full or (first and first == second):
        reasons.insert(0, "name")
        if shared or (full and "birthday" in reasons):
            return SURE, reasons
        # The same full name alone is a good hint, the same first name alone is none.
        return (LIKELY, reasons) if full else (0, [])
    if not shared:
        # Born on the same day, and the names are the same but for a typo
        if "birthday" in reasons and _nearly_same(first, second):
            return LIKELY, ["similar_name", *reasons]
        return 0, []
    if not first or not second:
        return LIKELY, reasons
    family = name_words(one["family_name"])
    if family and family == name_words(two["family_name"]):
        # "Steffi" and "Stephanie", with the same number
        if same_first_name(first - family, second - family):
            sure = SURE if "birthday" in reasons else LIKELY
            return sure, ["name", *reasons]
        # Born on the same day as well. Only twins would be two people.
        if "birthday" in reasons and "-" not in (
            one["birthday"][0],
            two["birthday"][0],
        ):
            return LIKELY, reasons
    if first < second or second < first:
        return LIKELY, ["similar_name", *reasons]
    # Families share numbers, so different names need to be the same but for a typo.
    if _nearly_same(first, second):
        return LIKELY, ["similar_name", *reasons]
    return 0, []


def _nearly_same(one: frozenset[str], two: frozenset[str]) -> bool:
    names = (" ".join(sorted(words)) for words in (one, two))
    return SequenceMatcher(None, *names).ratio() >= 0.88


def _judge(
    one: dict[str, Any],
    two: dict[str, Any],
    linked: Collection[str],
    *,
    numbers: bool = False,
) -> tuple[float, list[str]]:
    """Compare two contacts, but believe the user who said that they are one person.

    With numbers, the same phone number is enough, whatever else is different.
    """
    if pair_key(one["id"], two["id"]) in linked:
        return SURE, ["chosen"]
    score, reasons = compare(one, two)
    if not score and numbers and _shared_number(one, two):
        return SAME_NUMBER, ["phone"]
    return score, reasons


def _shared_number(one: dict[str, Any], two: dict[str, Any]) -> bool:
    return any(
        same_phone(a["value"], b["value"]) for a in one["phones"] for b in two["phones"]
    )


def _candidates(
    contacts: list[dict[str, Any]], linked: Collection[str] = ()
) -> set[tuple[int, int]]:
    buckets: dict[tuple[str, Any], set[int]] = defaultdict(set)
    for i, contact in enumerate(contacts):
        for phone in contact["phones"]:
            if len(digits := phone_digits(phone["value"])) >= 7:
                buckets["phone", digits[-7:]].add(i)
        for email in contact["emails"]:
            buckets["email", email["value"].casefold()].add(i)
        if contact["birthday"]:
            buckets["birthday", contact["birthday"][-5:]].add(i)
        for name in _full_names(contact) | _short_names(contact):
            buckets["name", name].add(i)
    index = {c["id"]: i for i, c in enumerate(contacts)} if linked else {}
    chosen = [[index.get(i) for i in key.split("|")] for key in linked]
    return {
        pair
        for members in buckets.values()
        if len(members) <= MAX_SHARED
        for pair in combinations(sorted(members), 2)
    } | {(min(a, b), max(a, b)) for a, b in chosen if a is not None and b is not None}


def pair_key(one: str, two: str) -> str:
    """Return a key for two ids in any order."""
    return "|".join(sorted((one, two)))


def duplicates(
    contacts: Iterable[dict[str, Any]],
    dismissed: set[str],
    linked: Collection[str] = (),
) -> list[dict[str, Any]]:
    """Return groups of contacts from one account that are probably the same person."""
    contacts = list(contacts)
    by_id = {c["id"]: c for c in contacts}
    groups: list[dict[str, Any]] = []
    matches = []
    for a, b in _candidates(contacts, linked):
        one, two = contacts[a], contacts[b]
        if pair_key(one["id"], two["id"]) in dismissed:
            continue
        score, reasons = _judge(one, two, linked, numbers=True)
        if score:
            matches.append((score, one["id"], two["id"], reasons))
    # Surest first, so that a weak link never joins what a strong one keeps apart.
    for score, one, two, reasons in sorted(matches, key=lambda m: (-m[0], m[1], m[2])):
        found = [g for g in groups if one in g["ids"] or two in g["ids"]]
        if score == SAME_NUMBER:
            # Always listed, but on its own: it never adds anyone to a group, and has to
            # wait until the group is dealt with.
            if all(g["score"] == SAME_NUMBER for g in found):
                pair = {"ids": sorted((one, two)), "score": score, "reasons": reasons}
                groups.append(pair)
            continue
        merged = {
            "ids": sorted({one, two, *(i for g in found for i in g["ids"])}),
            "score": min([score, *(g["score"] for g in found)]),
            "reasons": list(
                dict.fromkeys([*(r for g in found for r in g["reasons"]), *reasons])
            ),
        }
        if len(merged["ids"]) > MAX_GROUP or (found and score < SURE):
            continue
        if any(
            pair_key(a, b) in dismissed or _different_birthdays(by_id[a], by_id[b])
            for a, b in combinations(merged["ids"], 2)
        ):
            continue
        groups = [g for g in groups if g not in found] + [merged]
    return sorted(groups, key=lambda g: (-g["score"], g["ids"]))


def photo_suggestions(
    contacts: list[dict[str, Any]], linked: Collection[str] = ()
) -> list[dict[str, Any]]:
    """Return contacts of whom another account has a different photo.

    One that would replace a photo is suggested only if it is known to be different.
    """
    result = []
    for a, b in _candidates(contacts, linked):
        for one, two in ((contacts[a], contacts[b]), (contacts[b], contacts[a])):
            if (
                two["photo"]
                and _same_photo(one, two) is not True
                and (not one["own_photo"] or _same_photo(one, two) is False)
                and one["source"]["entry_id"] != two["source"]["entry_id"]
                and _judge(one, two, linked)[0]
            ):
                result.append(
                    {
                        "entry_id": one["source"]["entry_id"],
                        "contact_id": one["id"],
                        "from_entry_id": two["source"]["entry_id"],
                        "from_contact_id": two["id"],
                        "photo": two["photo"],
                    }
                )
    return result


_COUNTRIES = {"de", "deutschland", "germany"}


def _address_words(address: str) -> frozenset[str]:
    text = re.sub(r"str(asse|aße|\.)", "str ", address.casefold().replace("ß", "ss"))
    text = re.sub(r"(?<=[^\W\d_])str\b", " str", text)
    return name_words(text) - _COUNTRIES


def _same_address(one: str, two: str) -> bool:
    first, second = _address_words(one), _address_words(two)
    return first <= second or second <= first


def _same_link(one: str, two: str) -> bool:
    first, second = (
        re.sub(r"^https?://(www\.)?|/$", "", v.strip().casefold()) for v in (one, two)
    )
    return first == second


class Relations:
    """Finds relationships between people who are both in both accounts.

    Google saves only a name, so it has to be the name that the other account uses.
    """

    def __init__(
        self,
        contacts: list[dict[str, Any]],
        pairs: list[tuple[dict[str, Any], dict[str, Any]]],
    ) -> None:
        """Remember who is called what, and who is the same person."""
        self._names: defaultdict[tuple[str, frozenset[str]], dict[str, Any]] = (
            defaultdict(dict)
        )
        # Without second first names, for when nobody has exactly that name
        self._short: defaultdict[tuple[str, frozenset[str]], dict[str, Any]] = (
            defaultdict(dict)
        )
        for contact in contacts:
            entry_id = contact["source"]["entry_id"]
            for name in {name_words(contact["name"]), *_full_names(contact)}:
                self._names[entry_id, name][contact["id"]] = contact
            for name in _short_names(contact):
                self._short[entry_id, name][contact["id"]] = contact
        self._twins = {
            (a["id"], b["source"]["entry_id"]): b
            for one, two in pairs
            for a, b in ((one, two), (two, one))
        }

    def find(self, contact: dict[str, Any], name: str) -> dict[str, Any] | None:
        """Return who has that name in the contact's account, if it is only one."""
        key = contact["source"]["entry_id"], name_words(name)
        found = self._names.get(key) or self._short.get(key, {})
        return next(iter(found.values())) if len(found) == 1 else None

    def missing(
        self, contact: dict[str, Any], other: dict[str, Any]
    ) -> list[dict[str, str]]:
        """Return other's relationships that contact lacks."""
        have = {contact["id"]}
        for relation in contact["relations"]:
            if known := self.find(contact, relation["value"]):
                have.add(known["id"])
        result = []
        for relation in other["relations"]:
            person = self.find(other, relation["value"])
            twin = person and self._twins.get(
                (person["id"], contact["source"]["entry_id"])
            )
            if twin and twin["id"] not in have:
                have.add(twin["id"])
                result.append({"value": twin["name"], "type": relation["type"]})
        return result


def missing_from(
    contact: dict[str, Any],
    other: dict[str, Any],
    relations: Relations | None = None,
) -> dict[str, Any]:
    """Return what other knows about the person that contact does not.

    Notes and labels are left out: they are personal.
    """
    result: dict[str, Any] = {}
    for field, same in (
        ("phones", same_phone),
        ("emails", lambda a, b: a.casefold() == b.casefold()),
        ("addresses", _same_address),
        ("links", _same_link),
    ):
        have = [v["value"] for v in contact[field]]
        new = []
        for value in other[field]:
            if not any(h == value["value"] or same(h, value["value"]) for h in have):
                have.append(value["value"])
                new.append(
                    {
                        k: v
                        for k, v in value.items()
                        if k not in ("latitude", "longitude", "not_found")
                    }
                )
        if new:
            result[field] = new
    if other["birthday"] and (
        not contact["birthday"]
        or (contact["birthday"][0] == "-" and other["birthday"][0] != "-")
    ):
        result["birthday"] = other["birthday"]
    for field in ("company", "job_title"):
        if other[field] and not contact[field]:
            result[field] = other[field]
    have = {a.casefold() for a in (*contact["aliases"], contact["given_name"])}
    if new := [a for a in other["aliases"] if a.casefold() not in have]:
        result["aliases"] = new
    # None: hidden from this user, so there is nothing to compare.
    if contact.get("ibans") is not None and (
        new := [i for i in other.get("ibans") or [] if i not in contact["ibans"]]
    ):
        result["ibans"] = new
    if relations and (new := relations.missing(contact, other)):
        result["relations"] = new
    if (
        other["photo"]
        and other["photo"] != contact["photo"]
        and (not contact["photo"] or _newer_photo(contact, other))
    ):
        result["photo"] = other["photo"]
    return result


def differences(one: dict[str, Any], two: dict[str, Any]) -> dict[str, list[str]]:
    """Return what both have, but not the same. Only one of the two can stay."""
    result = {}
    names = [f"{c['given_name']} {c['family_name']}".strip() for c in (one, two)]
    for field, values in (
        ("name", names),
        ("company", [one["company"], two["company"]]),
        ("job_title", [one["job_title"], two["job_title"]]),
    ):
        if all(values) and values[0] != values[1]:
            result[field] = values
    if _different_birthdays(one, two):
        result["birthday"] = [one["birthday"], two["birthday"]]
    # One of them can be the photo that the person chose for their Google account.
    if (
        _two_photos(one, two)
        and not _newer_photo(one, two)
        and not _newer_photo(two, one)
        and _same_photo(one, two) is False
    ):
        result["photo"] = [one["photo"], two["photo"]]
    return result


def _two_photos(one: dict[str, Any], two: dict[str, Any]) -> bool:
    """Return whether both show a photo, and at least one was set on the contact."""
    return bool(
        one["photo"] and two["photo"] and (one["own_photo"] or two["own_photo"])
    )


def _same_photo(one: dict[str, Any], two: dict[str, Any]) -> bool | None:
    """Return whether both photos are the same picture, or None if nobody looked yet."""
    if one["photo"] == two["photo"]:
        return True
    ids = one.get("photo_id"), two.get("photo_id")
    if None in ids:
        return None
    # A copy is as old as its original.
    return ids[0] == ids[1] or (
        one["own_photo"]
        and two["own_photo"]
        and 0 < one["photo_time"] == two["photo_time"]
    )


def identical(
    one: dict[str, Any], two: dict[str, Any], relations: Relations | None = None
) -> bool:
    """Return whether two accounts have the same about a person.

    Notes and labels don't count: they are personal.
    """
    return (
        not missing_from(one, two, relations)
        and not missing_from(two, one, relations)
        and not differences(one, two)
        and not (_two_photos(one, two) and not _same_photo(one, two))
    )


def _newer_photo(contact: dict[str, Any], other: dict[str, Any]) -> bool:
    """Return whether both have a photo and other's was set later."""
    if not contact["own_photo"] or not other["own_photo"]:
        return False
    one, two = contact.get("photo_time"), other.get("photo_time")
    return one is not None and two is not None and two > one


def account_differences(
    contacts: list[dict[str, Any]],
    editable: set[str],
    dismissed: set[str],
    linked: Collection[str] = (),
) -> list[dict[str, Any]]:
    """Return people in two accounts of which at least one lacks something."""
    result = []
    same = _same_pairs(contacts, dismissed, linked)
    relations = Relations(contacts, same)
    known = {c["id"] for people in same for c in people}
    for a, b in _candidates(contacts, linked):
        pair = sorted((contacts[a], contacts[b]), key=lambda c: c["id"])
        key = pair_key(pair[0]["id"], pair[1]["id"])
        if (
            pair[0]["source"]["entry_id"] == pair[1]["source"]["entry_id"]
            or key in dismissed
        ):
            continue
        score, reasons = _judge(*pair, linked, numbers=True)
        # Whoever is found in the other account already only shares the number.
        if not score or (score == SAME_NUMBER and known & {c["id"] for c in pair}):
            continue
        sides = [
            {
                "entry_id": one["source"]["entry_id"],
                "contact_id": one["id"],
                "missing": missing_from(one, two, relations)
                if one["source"]["entry_id"] in editable
                else {},
                # The photo replaces an older one.
                "newer_photo": one["source"]["entry_id"] in editable
                and _newer_photo(one, two),
            }
            for one, two in (pair, pair[::-1])
        ]
        differs = (
            differences(*pair) if any(s["entry_id"] in editable for s in sides) else {}
        )
        if not differs and not any(s["missing"] for s in sides):
            continue
        # Leaving things as they are holds until something else is missing. Photo addresses
        # change by themselves, so only whether there is one counts.
        lacks = [
            s["missing"]
            | {"photo": "photo" in s["missing"]}
            | ({"photo_time": two["photo_time"]} if s["newer_photo"] else {})
            for s, two in zip(sides, pair[::-1], strict=True)
        ]
        if differs:
            photos = [c.get("photo_id") for c in pair] if "photo" in differs else []
            lacks.append(differs | {"photo": photos})
        digest = hashlib.sha256(json.dumps(lacks, sort_keys=True).encode()).hexdigest()
        ignore = f"keep:{key}:{digest[:16]}"
        if ignore not in dismissed:
            result.append(
                {
                    "score": score,
                    "reasons": reasons,
                    "sides": sides,
                    "differs": differs,
                    "ignore": ignore,
                }
            )
    return sorted(result, key=lambda r: (-r["score"], r["ignore"]))


def in_several_accounts(
    contacts: list[dict[str, Any]], linked: Collection[str] = ()
) -> set[str]:
    """Return the ids of contacts that another account probably has as well."""
    return {
        c["id"]
        for a, b in _candidates(contacts, linked)
        for c in (contacts[a], contacts[b])
        if contacts[a]["source"]["entry_id"] != contacts[b]["source"]["entry_id"]
        and _judge(contacts[a], contacts[b], linked, numbers=True)[0]
    }


def _same_pairs(
    contacts: list[dict[str, Any]],
    dismissed: set[str],
    linked: Collection[str] = (),
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Return pairs of contacts with the same name in two accounts that are one person.

    Unclear cases, such as two contacts of that name in one account, are left out.
    """
    pairs = []
    # Whoever the user chose a partner for, per account, has no other one there.
    chosen: set[tuple[str, str]] = set()
    partners: dict[tuple[str, str], int] = defaultdict(int)
    for a, b in sorted(
        _candidates(contacts, linked),
        key=lambda p: (
            pair_key(contacts[p[0]]["id"], contacts[p[1]]["id"]) not in linked,
            p,
        ),
    ):
        one, two = contacts[a], contacts[b]
        first, second = one["source"]["entry_id"], two["source"]["entry_id"]
        if first == second or pair_key(one["id"], two["id"]) in dismissed:
            continue
        score, reasons = _judge(one, two, linked)
        sides = {(one["id"], second), (two["id"], first)}
        if "chosen" in reasons:
            chosen |= sides
        elif chosen & sides:
            continue
        if score and {"name", "chosen"} & set(reasons):
            pairs.append((one, two))
            partners[one["id"], second] += 1
            partners[two["id"], first] += 1
    return [
        (one, two)
        for one, two in pairs
        if partners[one["id"], two["source"]["entry_id"]] == 1
        and partners[two["id"], one["source"]["entry_id"]] == 1
    ]


def same_people(
    contacts: list[dict[str, Any]],
    dismissed: set[str],
    only_identical: bool = False,
    linked: Collection[str] = (),
) -> list[list[dict[str, str]]]:
    """Return where to find people who are in two accounts."""
    pairs = _same_pairs(contacts, dismissed, linked)
    if only_identical:
        relations = Relations(contacts, pairs)
        pairs = [(a, b) for a, b in pairs if identical(a, b, relations)]
    return [
        [{"entry_id": c["source"]["entry_id"], "contact_id": c["id"]} for c in pair]
        for pair in pairs
    ]
