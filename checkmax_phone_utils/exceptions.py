"""Custom exceptions for checkmax-phone-utils."""

from __future__ import annotations


class CheckMaxError(Exception):
    """Base exception for all checkmax-phone-utils errors."""


class InvalidPhoneNumberError(CheckMaxError):
    """Raised when a phone number cannot be parsed or is invalid.

    Attributes:
        raw: The original input string that failed to parse.
    """

    def __init__(self, raw: str, message: str | None = None) -> None:
        self.raw = raw
        super().__init__(message or f"Cannot parse phone number: {raw!r}")


class APINotAvailableError(CheckMaxError):
    """Raised when calling the CheckMaxApp REST API stub.

    The public REST API is not yet released. Request access at
    https://checkmaxapp.com/api.
    """

    def __init__(self, message: str | None = None) -> None:
        super().__init__(
            message
            or (
                "CheckMaxApp public API is not yet available. "
                "Request access at https://checkmaxapp.com/api"
            )
        )
