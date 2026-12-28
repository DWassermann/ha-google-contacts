"""Write phone numbers in one way, with the country code."""

from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Any

from .matching import same_phone

# Countries whose numbers start with a 0 at home that is dropped after the country code
_CODES = {"DE": "49", "AT": "43", "CH": "41"}

# German area codes with three digits. Two digits: Berlin, Hamburg, Frankfurt, Munich.
_TWO = ("30", "40", "69", "89")
_THREE = tuple(
    """
    201 202 203 208 209 212 214 221 228 231 234 241 251 261 271 281 291
    335 340 341 345 351 355 361 365 371 375 381 385 391 395
    421 431 441 451 461 471 481 491 511 521 531 541 551 561 571 581 591
    611 621 631 641 651 661 671 681 711 721 731 741 751 761 771 781 791
    811 821 831 841 851 861 871 881 906 911 921 931 941 951 961 971 981 991
    """.split()
)


def _area(number: str) -> int | None:
    """Return how many digits of a German number come before the space."""
    if number.startswith(("152", "157")):
        return 4
    if number.startswith(("15", "16", "17", "800")):
        return 3
    if number.startswith(_TWO):
        return 2
    if number.startswith(_THREE):
        return 3
    # The rest in the east has four or five digits, and 1 and 9 are mostly services.
    return 4 if number[0] in "2456789" and not number.startswith("900") else None


def tidy(phone: str, country: str | None) -> str:
    """Return a number with its country code, or as it is if that is not certain."""
    # Copied numbers can hold invisible marks for the writing direction, or a comma.
    text = "".join(c for c in phone if unicodedata.category(c) != "Cf")
    text = " ".join(text.split()).rstrip(" ,;")
    if not re.fullmatch(r"(\+|00)?[\d\s()/.\-–]+", text):
        return phone
    international = re.sub(r"^00\s*", "+", text)
    digits = re.sub(r"\D", "", international.replace("(0)", ""))
    home = _CODES.get(country or "")
    if international.startswith("+"):
        code = next((c for c in _CODES.values() if digits.startswith(c)), None)
        if code is None:
            # Another country: only the 00 is replaced, its spacing may be right.
            return international
        number = digits[len(code) :].lstrip("0")
    elif home and digits.startswith("0"):
        code, number = home, digits.lstrip("0")
    else:
        return phone
    # Emergency numbers, mailboxes and typing errors stay as they are.
    if not 7 <= len(number) <= 12:
        return phone
    if code != "49":
        parts = international.split()
        clean = re.fullmatch(r"\+\d+( \d+)+", international)
        return " ".join(parts) if clean else f"+{code} {number}"
    at = _area(number)
    return f"+49 {number[:at]} {number[at:]}" if at else f"+49 {number}"


def ignore_key(contact_id: str, value: str) -> str:
    """Return the key under which a number is left as it is."""
    digest = hashlib.sha256(value.encode()).hexdigest()[:16]
    return f"tel:{contact_id}:{digest}"


def proposals(
    contacts: list[dict[str, Any]], country: str | None, ignored: set[str]
) -> list[dict[str, Any]]:
    """Return numbers to write differently, and those that a contact has twice."""
    result = []
    for contact in contacts:
        kept: list[str] = []
        for phone in contact["phones"]:
            value = phone["value"]
            text = tidy(value, country)
            twice = next((k for k in kept if same_phone(k, text)), None)
            if twice is None:
                kept.append(text)
                if text == value:
                    continue
            key = ignore_key(contact["id"], value if twice is None else f"2:{value}")
            if key not in ignored:
                result.append(
                    {
                        "contact_id": contact["id"],
                        "seen": contact["updated"],
                        "original": value,
                        "text": twice or text,
                        "phone": twice or text,
                        "twice": twice is not None,
                        "key": key,
                    }
                )
    return result
