"""Normalize raw phone strings to canonical E.164 form."""

from __future__ import annotations

import re
from typing import Optional

import phonenumbers
from phonenumbers import NumberParseException


_NON_DIGIT_OR_PLUS_RE = re.compile(r"[^\d+]")


def clean(raw: str) -> str:
    """Strip every character that is not a digit or a leading ``+``.

    A ``+`` is preserved only when it appears at the very start; any
    other ``+`` characters are removed. The result is a pure digit
    string (optionally with a single leading ``+``).

    Args:
        raw: Any string that might contain a phone number.

    Returns:
        Cleaned string, possibly empty.

    Examples:
        >>> clean("+7 (916) 123-45-67")
        '+79161234567'
        >>> clean("8 916 123-45-67")
        '89161234567'
        >>> clean("phone: +1-415-555-2671 ext 99")
        '+14155552671'
        >>> clean("")
        ''
    """
    if not raw or not isinstance(raw, str):
        return ""

    stripped = raw.strip()
    has_plus = stripped.startswith("+")
    digits = _NON_DIGIT_OR_PLUS_RE.sub("", stripped)
    digits = digits.replace("+", "")
    return ("+" + digits) if has_plus else digits


def normalize(raw: str, default_region: str = "RU") -> Optional[str]:
    """Convert any phone-shaped string to canonical E.164 form.

    This is the safe high-level entry point: it cleans the input,
    attempts a parse against ``default_region`` if no country code is
    present, validates the result, and returns the canonical
    ``+CCNNNNNNNNNNN`` form.

    Args:
        raw: User input, e.g. ``"+7 (916) 123-45-67"`` or
            ``"8 916 123-45-67"``.
        default_region: ISO 3166-1 alpha-2 region used when ``raw`` has
            no international prefix. Defaults to ``"RU"``.

    Returns:
        Canonical E.164 string, or ``None`` if the input cannot be
        parsed or is not a valid phone number.

    Examples:
        >>> normalize("+7 (916) 123-45-67")
        '+79161234567'
        >>> normalize("8 916 123-45-67", default_region="RU")
        '+79161234567'
        >>> normalize("+1 415 555 2671")
        '+14155552671'
        >>> normalize("garbage") is None
        True
        >>> normalize("") is None
        True
    """
    if not raw or not isinstance(raw, str):
        return None

    cleaned = clean(raw)
    if not cleaned:
        return None

    try:
        parsed = phonenumbers.parse(cleaned, default_region)
    except NumberParseException:
        return None

    if not phonenumbers.is_valid_number(parsed):
        return None

    return phonenumbers.format_number(
        parsed, phonenumbers.PhoneNumberFormat.E164
    )
