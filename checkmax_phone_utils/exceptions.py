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


class APIError(CheckMaxError):
    """Raised on a non-success response from the CheckMaxApp REST API.

    Attributes:
        status_code: HTTP status code, when available (else ``None``).
    """

    def __init__(self, message: str, status_code: int | None = None) -> None:
        self.status_code = status_code
        super().__init__(message)


class AuthError(APIError):
    """HTTP 401 — API key missing, malformed, or revoked.

    Get or rotate your key via the CheckMaxApp Telegram bot. See
    https://checkmaxapp.com/api.
    """

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or "invalid or missing API key", status_code=401)


class InsufficientBalanceError(APIError):
    """HTTP 402 — key is valid but the balance cannot cover the request.

    Nothing is charged on a 402. Top up and retry. See
    https://checkmaxapp.com/pricing.
    """

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or "insufficient balance", status_code=402)


class APINotAvailableError(APIError):
    """Deprecated. Kept for backwards compatibility with 0.1.x.

    The public API is live; this is no longer raised by the client.
    """

    def __init__(self, message: str | None = None) -> None:
        super().__init__(
            message or "CheckMaxApp API. See https://checkmaxapp.com/api"
        )
