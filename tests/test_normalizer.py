"""Tests for checkmax_phone_utils.normalizer."""

from __future__ import annotations

import pytest

from checkmax_phone_utils.normalizer import clean, normalize


class TestClean:
    def test_strips_spaces_and_punctuation(self) -> None:
        assert clean("+7 (916) 123-45-67") == "+79161234567"

    def test_preserves_leading_plus(self) -> None:
        assert clean("+14155552671") == "+14155552671"

    def test_strips_inner_plus(self) -> None:
        assert clean("+79+161234567") == "+79161234567"

    def test_national_format_keeps_leading_8(self) -> None:
        assert clean("8 916 123-45-67") == "89161234567"

    def test_strips_surrounding_text(self) -> None:
        # Input doesn't start with '+', so no leading '+' is preserved;
        # all digits (including the trailing extension) are kept.
        assert clean("phone: +1-415-555-2671 ext 99") == "1415555267199"

    def test_preserves_leading_plus_with_trailing_text(self) -> None:
        assert clean("+1-415-555-2671 ext 99") == "+1415555267199"

    def test_empty_returns_empty(self) -> None:
        assert clean("") == ""

    def test_only_punctuation_returns_empty(self) -> None:
        assert clean("---()") == ""

    def test_non_string_returns_empty(self) -> None:
        assert clean(None) == ""  # type: ignore[arg-type]


class TestNormalize:
    def test_ru_pretty_format(self) -> None:
        assert normalize("+7 (916) 123-45-67") == "+79161234567"

    def test_ru_national_with_default_region(self) -> None:
        assert normalize("8 916 123-45-67", default_region="RU") == "+79161234567"

    def test_already_e164(self) -> None:
        assert normalize("+14155552671") == "+14155552671"

    def test_us_pretty(self) -> None:
        assert normalize("+1 415 555 2671") == "+14155552671"

    def test_garbage_returns_none(self) -> None:
        assert normalize("garbage") is None

    def test_empty_returns_none(self) -> None:
        assert normalize("") is None

    def test_non_string_returns_none(self) -> None:
        assert normalize(None) is None  # type: ignore[arg-type]

    def test_too_short_returns_none(self) -> None:
        assert normalize("+7 12") is None


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("+7 (916) 123-45-67", "+79161234567"),
        ("8 916 123-45-67", "+79161234567"),
        ("+1-415-555-2671", "+14155552671"),
        ("+44 20 7946 0958", "+442079460958"),
    ],
)
def test_normalize_parametrized(raw: str, expected: str) -> None:
    assert normalize(raw) == expected
