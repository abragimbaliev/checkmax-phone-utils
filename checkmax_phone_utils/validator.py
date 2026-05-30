"""Format validation for phone numbers.

Wraps Google's libphonenumber (Python port `phonenumbers`) and exposes
ergonomic helpers that return plain types instead of library objects.

These functions perform *format* validation only — they verify the input
has a structurally valid E.164 shape for the given region. They do NOT
check whether the number is in service or registered on MAX messenger;
for that, use :class:`checkmax_phone_utils.CheckMaxClient`.
"""

from __future__ import annotations

from typing import Optional

import phonenumbers
from phonenumbers import NumberParseException, PhoneNumberType


def validate_e164(raw: str, region: str = "RU") -> tuple[bool, Optional[str]]:
    """Validate a raw phone string and return the canonical E.164 form.

    Args:
        raw: User-supplied phone number, e.g. ``"+7 (916) 123-45-67"``.
        region: ISO 3166-1 alpha-2 region used when the input has no
            international prefix. Defaults to ``"RU"``.

    Returns:
        A tuple ``(is_valid, e164)``. When valid, ``e164`` is a string
        like ``"+79161234567"``. When invalid, ``e164`` is ``None``.

    Examples:
        >>> validate_e164("+7 (916) 123-45-67")
        (True, '+79161234567')
        >>> validate_e164("89161234567", region="RU")
        (True, '+79161234567')
        >>> validate_e164("not a phone")
        (False, None)
        >>> validate_e164("")
        (False, None)
    """
    if not raw or not isinstance(raw, str):
        return False, None

    try:
        parsed = phonenumbers.parse(raw, region)
    except NumberParseException:
        return False, None

    if not phonenumbers.is_valid_number(parsed):
        return False, None

    return True, phonenumbers.format_number(
        parsed, phonenumbers.PhoneNumberFormat.E164
    )


def is_mobile(e164: str) -> bool:
    """Return True if the given E.164 number is a mobile line.

    Some carriers in some countries use overlapping ranges for mobile
    and fixed lines; in those cases this returns ``True`` for
    ``FIXED_LINE_OR_MOBILE`` as well.

    Args:
        e164: Phone number in E.164 form, e.g. ``"+79161234567"``.

    Returns:
        True if the number is mobile (or mobile-or-fixed), False
        otherwise — including the case where the input cannot be parsed.

    Examples:
        >>> is_mobile("+79161234567")
        True
        >>> is_mobile("garbage")
        False
    """
    if not e164 or not isinstance(e164, str):
        return False

    try:
        parsed = phonenumbers.parse(e164, None)
    except NumberParseException:
        return False

    number_type = phonenumbers.number_type(parsed)
    return number_type in (
        PhoneNumberType.MOBILE,
        PhoneNumberType.FIXED_LINE_OR_MOBILE,
    )


def detect_region(raw: str) -> Optional[str]:
    """Detect the ISO 3166-1 alpha-2 region of a raw phone number.

    The input must contain a country prefix (``+`` or ``00``) for this
    to succeed; otherwise we cannot disambiguate the region.

    Args:
        raw: A phone string with international prefix, e.g.
            ``"+79161234567"``.

    Returns:
        Two-letter ISO region (e.g. ``"RU"``) or ``None`` if the number
        cannot be parsed or its region cannot be determined.

    Examples:
        >>> detect_region("+79161234567")
        'RU'
        >>> detect_region("+14155552671")
        'US'
        >>> detect_region("89161234567")  # no country prefix
        >>> detect_region("")
    """
    if not raw or not isinstance(raw, str):
        return None

    try:
        parsed = phonenumbers.parse(raw, None)
    except NumberParseException:
        return None

    region = phonenumbers.region_code_for_number(parsed)
    return region if region and region != "ZZ" else None
