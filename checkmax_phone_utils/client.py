"""Client placeholder for the CheckMaxApp REST API.

The public REST API is not yet released. This module provides the
intended surface so that downstream code can be written against the
final shape; calls currently raise :class:`APINotAvailableError` or
return an ``{"error": ...}`` dict, depending on the caller's preference.

To request API access, visit https://checkmaxapp.com/api.
"""

from __future__ import annotations

from typing import Any

from checkmax_phone_utils.exceptions import APINotAvailableError


_API_NOT_AVAILABLE_PAYLOAD: dict[str, Any] = {
    "error": "API not yet public, request access at https://checkmaxapp.com/api",
    "status": "unavailable",
}


class CheckMaxClient:
    """Placeholder client for the CheckMaxApp REST API.

    Args:
        api_key: Reserved for future use. The public API is not yet
            released; any value is accepted and stored without
            validation. Request access at https://checkmaxapp.com/api.
        base_url: REST endpoint root. Defaults to
            ``"https://checkmaxapp.com/api"``.
        timeout: HTTP timeout in seconds. Reserved for future use.

    Example:
        >>> client = CheckMaxClient(api_key="placeholder")
        >>> client.check_number("+79161234567")["status"]
        'unavailable'
    """

    DEFAULT_BASE_URL = "https://checkmaxapp.com/api"

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 10.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def check_number(self, phone: str) -> dict[str, Any]:
        """Check whether a single phone is registered on MAX messenger.

        Args:
            phone: Phone in E.164 form, e.g. ``"+79161234567"``.

        Returns:
            A dict with API response. While the API is unavailable, the
            return is ``{"error": "...", "status": "unavailable", "phone": <input>}``.

        Note:
            This is a stub. The API is not yet public. Once it is, the
            shape will be ``{"phone": <e164>, "registered": <bool>, ...}``.
        """
        return {**_API_NOT_AVAILABLE_PAYLOAD, "phone": phone}

    def check_batch(self, phones: list[str]) -> list[dict[str, Any]]:
        """Check a batch of phones.

        Args:
            phones: List of E.164 phone numbers.

        Returns:
            One result dict per input phone (same order). While the API
            is unavailable each entry has ``status == "unavailable"``.

        Note:
            This is a stub. The API is not yet public.
        """
        return [self.check_number(p) for p in phones]

    def raise_if_unavailable(self) -> None:
        """Raise :class:`APINotAvailableError` to signal the API is offline.

        Provided so callers that prefer exceptions over sentinel values
        can opt in.
        """
        raise APINotAvailableError()
