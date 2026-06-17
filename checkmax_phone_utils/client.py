"""Client for the CheckMaxApp REST API.

A small, dependency-free (stdlib ``urllib``) client for the CheckMaxApp
phone-validation API — verify whether a phone number is registered on the
MAX messenger and retrieve the public profile name, for anti-fraud,
list hygiene and CRM enrichment.

Get an API key from the CheckMaxApp Telegram bot, then:

    >>> from checkmax_phone_utils import CheckMaxClient
    >>> client = CheckMaxClient(api_key="mxk_...")
    >>> client.check(["79001234567"])          # doctest: +SKIP
    [{'phone': '79001234567', 'status': 'registered',
      'first_name': 'Ivan', 'last_name': 'Petrov'}]

Full docs: https://checkmaxapp.com/api
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from checkmax_phone_utils.exceptions import (
    APIError,
    AuthError,
    InsufficientBalanceError,
)

__all__ = ["CheckMaxClient"]


class CheckMaxClient:
    """Client for the CheckMaxApp phone-validation REST API.

    Args:
        api_key: Personal API key (``mxk_`` + 64 hex chars). Obtain and
            rotate it via the CheckMaxApp Telegram bot. Sent only in the
            ``X-API-Key`` header — never in the query string.
        base_url: API root. Defaults to the public endpoint.
        timeout: Per-request HTTP timeout in seconds.

    See https://checkmaxapp.com/api for the full reference.
    """

    DEFAULT_BASE_URL = "https://api.maxcheck.online/v1"

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # ---- HTTP plumbing -------------------------------------------------

    def _request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        auth: bool = True,
    ) -> Any:
        url = f"{self.base_url}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {"Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        if auth:
            headers["X-API-Key"] = self.api_key

        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "ignore")
            if exc.code == 401:
                raise AuthError(detail or "invalid or missing API key") from exc
            if exc.code == 402:
                raise InsufficientBalanceError(detail or "insufficient balance") from exc
            raise APIError(f"HTTP {exc.code}: {detail[:300]}", status_code=exc.code) from exc
        except urllib.error.URLError as exc:
            raise APIError(f"network error: {exc.reason}") from exc

    # ---- Endpoints -----------------------------------------------------

    def health(self) -> dict[str, Any]:
        """``GET /health`` — service health (no auth). Returns pool status."""
        return self._request("GET", "/health", auth=False)

    def balance(self) -> dict[str, Any]:
        """``GET /balance`` — current balance, tier discount and effective price."""
        return self._request("GET", "/balance")

    def usage(self) -> dict[str, Any]:
        """``GET /usage`` — counters of successfully billed checks per window."""
        return self._request("GET", "/usage")

    def check(self, phones: list[str]) -> list[dict[str, Any]]:
        """``POST /check`` — synchronously verify a list of phone numbers.

        Args:
            phones: Phone numbers (digits, e.g. ``"79001234567"``). Best for
                up to ~1000 numbers; for more, use :meth:`batch_create`.

        Returns:
            One result per input number, each with ``phone``, ``status``
            (``registered`` / ``not_found`` / ``error``) and, when
            registered, ``first_name`` / ``last_name``.
        """
        return self._request("POST", "/check", {"phones": phones})

    def batch_create(self, phones: list[str]) -> dict[str, Any]:
        """``POST /batch`` — submit an async batch job for large lists.

        Returns a job descriptor including its ``id``; poll
        :meth:`batch_status` and fetch results with :meth:`batch_download`.
        """
        return self._request("POST", "/batch", {"phones": phones})

    def batch_status(self, job_id: str) -> dict[str, Any]:
        """``GET /batch/{id}`` — status/progress of an async batch job."""
        return self._request("GET", f"/batch/{job_id}")

    def batch_download(self, job_id: str) -> bytes:
        """``GET /batch/{id}/download`` — fetch finished batch results (CSV bytes)."""
        url = f"{self.base_url}/batch/{job_id}/download"
        req = urllib.request.Request(
            url, method="GET", headers={"X-API-Key": self.api_key}
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 401:
                raise AuthError("invalid or missing API key") from exc
            raise APIError(f"HTTP {exc.code}", status_code=exc.code) from exc
        except urllib.error.URLError as exc:
            raise APIError(f"network error: {exc.reason}") from exc
