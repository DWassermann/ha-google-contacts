"""Keep relationships on both sides, since Google saves them on one contact only."""

from __future__ import annotations

import hashlib
from typing import Any

from .matching import Relations

_PARTNERS = {"spouse", "partner", "domesticPartner"}
_PARENTS = {"mother", "father", "parent"}
_SIBLINGS = {"brother", "sister", "sibling"}
_FEMALE = {"mother", "sister"}
_MALE = {"father", "brother"}

# What fits on the other side
_FITTING: dict[str, set[str]] = {
    **dict.fromkeys(_PARTNERS, _PARTNERS),
    **dict.fromkeys(_PARENTS, {"child"}),
    **dict.fromkeys(_SIBLINGS, _SIBLINGS),
    "child": _PARENTS,
    "relative": {"relative"},
    "friend": {"friend"},
    "manager": {"employee", "assistant"},
    "employee": {"manager"},
    "assistant": {"manager"},
}

type Contact = dict[str, Any]


class Sides:
    """Relationships between the contacts of one account."""

    def __init__(self, contacts: list[Contact]) -> None:
        """Remember who is called what."""
        self._contacts = contacts
        self._names = Relations(contacts, [])
        self._female: set[str] = set()
        self._male: set[str] = set()
        for contact in contacts:
            for relation in contact["relations"]:
                kind = relation["type"]
                if kind in _FEMALE | _MALE and (person := self.find(contact, relation)):
                    (self._female if kind in _FEMALE else self._male).add(person["id"])

    def find(self, contact: Contact, relation: dict[str, str]) -> Contact | None:
        """Return whom a relationship leads to, if that is clear."""
        found = self._names.find(contact, relation["value"])
        return found if found and found["id"] != contact["id"] else None

    def is_called(self, contact: Contact) -> bool:
        """Return whether the contact's name leads to it and to nobody else."""
        found = self._names.find(contact, contact["name"])
        return bool(contact["name"] and found and found["id"] == contact["id"])

    def counterpart(self, contact: Contact, kind: str) -> str | None:
        """Return what the contact is to someone who is its child, brother and so on."""
        if kind not in _FITTING:
            return None
        # Known only if somebody calls them mother or brother
        female = contact["id"] in self._female
        male = contact["id"] in self._male
        if kind == "child":
            return "parent" if female == male else "mother" if female else "father"
        if kind in _SIBLINGS:
            return "sibling" if female == male else "sister" if female else "brother"
        return {
            "manager": "employee",
            "assistant": "manager",
            "employee": "manager",
        }.get(kind, "child" if kind in _PARENTS else kind)


def ignore_key(contact_id: str, other_id: str) -> str:
    """Return the key under which a missing side is left out."""
    digest = hashlib.sha256(other_id.encode()).hexdigest()[:16]
    return f"rel:{contact_id}:{digest}"


def proposals(contacts: list[Contact], ignored: set[str]) -> list[dict[str, Any]]:
    """Return relationships that are saved on one of the two contacts only."""
    sides = Sides(contacts)
    result: dict[str, dict[str, Any]] = {}
    for contact in contacts:
        if not contact["relations"] or not sides.is_called(contact):
            continue
        for relation in contact["relations"]:
            other = sides.find(contact, relation)
            kind = sides.counterpart(contact, relation["type"])
            if not other or not kind:
                continue
            key = ignore_key(other["id"], contact["id"])
            if key in ignored or any(
                (back := sides.find(other, r)) and back["id"] == contact["id"]
                for r in other["relations"]
            ):
                continue
            result.setdefault(
                key,
                {
                    "contact_id": other["id"],
                    "seen": other["updated"],
                    "original": contact["name"],
                    "text": contact["name"],
                    "relation": kind,
                    "key": key,
                },
            )
    return list(result.values())


def mirrored(
    contacts: list[Contact], before: Contact | None, after: Contact
) -> list[tuple[Contact, list[dict[str, str]]]]:
    """Return the other contacts' new relationships after one contact was saved.

    What was added, changed, removed or renamed there is done on the other side as well.
    """
    now = Sides(contacts)
    if not now.is_called(after):
        return []
    then = Sides([before if before and c["id"] == after["id"] else c for c in contacts])
    new = {o["id"]: r["type"] for r in after["relations"] if (o := now.find(after, r))}
    old = {
        o["id"]: r["type"]
        for r in (before["relations"] if before else [])
        if before and (o := then.find(before, r))
    }
    result = []
    for other in contacts:
        if other["id"] == after["id"]:
            continue
        relations = [
            {"value": r["value"], "type": r["type"]} for r in other["relations"]
        ]
        kept: list[dict[str, str]] = []
        found = False
        was, wanted = old.get(other["id"]), new.get(other["id"])
        kind = now.counterpart(after, wanted) if wanted is not None else None
        for relation in relations:
            if (person := now.find(other, relation)) is None or (
                person["id"] != after["id"]
            ):
                gone = then.find(other, relation) if before and not person else None
                if not gone or gone["id"] != after["id"]:
                    kept.append(relation)
                    continue
                # It used the name the contact had until now.
                relation = relation | {"value": after["name"]}
            if wanted is None and was and relation["type"] in _FITTING.get(was, ()):
                continue
            if (
                kind
                and wanted
                and wanted != was
                and relation["type"] not in _FITTING[wanted]
            ):
                relation = relation | {"type": kind}
            found = True
            kept.append(relation)
        if kind and not found:
            kept.append({"value": after["name"], "type": kind})
        if kept != relations:
            result.append((other, kept))
    return result
