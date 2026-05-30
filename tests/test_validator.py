"""Tests for checkmax_phone_utils.validator."""

from __future__ import annotations

import pytest

from checkmax_phone_utils.validator import (
    detect_region,
    is_mobile,
    validate_e164,
)


class TestValidateE164:
    def test_valid_ru_with_country_code(self) -> None:
        ok, e164 = validate_e164("+7 (916) 123-45-67", region="RU")
        assert ok is True
        assert e164 == "+79161234567"

    def test_valid_ru_national_format(self) -> None:
        ok, e164 = validate_e164("89161234567", region="RU")
        assert ok is True
        assert e164 == "+79161234567"

    def test_valid_us_number(self) -> None:
        ok, e164 = validate_e164("+1 415 555 2671", region="US")
        assert ok is True
        assert e164 == "+14155552671"

    def test_valid_uk_landline(self) -> None:
        ok, e164 = validate_e164("+44 20 7946 0958")
        assert ok is True
        assert e164 == "+442079460958"

    def test_garbage_returns_invalid(self) -> None:
        ok, e164 = validate_e164("not a phone")
        assert ok is False
        assert e164 is None

    def test_empty_string(self) -> None:
        ok, e164 = validate_e164("")
        assert ok is False
        assert e164 is None

    def test_none_typed_input(self) -> None:
        # Defensive — non-string inputs must not crash.
        ok, e164 = validate_e164(None)  # type: ignore[arg-type]
        assert ok is False
        assert e164 is None

    def test_too_short_number(self) -> None:
        ok, e164 = validate_e164("+7 123")
        assert ok is False
        assert e164 is None


class TestIsMobile:
    def test_ru_mobile_returns_true(self) -> None:
        # +7 9xx is the Russian mobile range.
        assert is_mobile("+79161234567") is True

    def test_uk_landline_returns_false(self) -> None:
        # London landline 020 ... is fixed-line, not mobile.
        assert is_mobile("+442079460958") is False

    def test_garbage_returns_false(self) -> None:
        assert is_mobile("not a phone") is False

    def test_empty_returns_false(self) -> None:
        assert is_mobile("") is False

    def test_non_string_returns_false(self) -> None:
        assert is_mobile(None) is False  # type: ignore[arg-type]


class TestDetectRegion:
    def test_ru_number(self) -> None:
        assert detect_region("+79161234567") == "RU"

    def test_us_number(self) -> None:
        assert detect_region("+14155552671") == "US"

    def test_uk_number(self) -> None:
        assert detect_region("+442079460958") == "GB"

    def test_no_country_prefix_returns_none(self) -> None:
        # Without a country prefix the region is ambiguous.
        assert detect_region("89161234567") is None

    def test_empty_returns_none(self) -> None:
        assert detect_region("") is None

    def test_garbage_returns_none(self) -> None:
        assert detect_region("not a phone") is None


@pytest.mark.parametrize(
    "raw,region,expected",
    [
        ("+7 (916) 123-45-67", "RU", "+79161234567"),
        ("8 916 123-45-67", "RU", "+79161234567"),
        ("+1 415 555 2671", "US", "+14155552671"),
    ],
)
def test_parametrized_valid_inputs(raw: str, region: str, expected: str) -> None:
    ok, e164 = validate_e164(raw, region=region)
    assert ok is True
    assert e164 == expected
