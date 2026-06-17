"""Tests for CheckMaxClient — fully mocked, no network calls."""

from __future__ import annotations

import io
import json
import urllib.error

import pytest

from checkmax_phone_utils import (
    CheckMaxClient,
    AuthError,
    InsufficientBalanceError,
    APIError,
)


class _FakeResp:
    def __init__(self, payload: bytes):
        self._payload = payload

    def read(self) -> bytes:
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _patch_urlopen(monkeypatch, *, payload=None, http_error=None):
    captured: dict = {}

    def fake_urlopen(req, timeout=None):
        captured["url"] = req.full_url
        captured["method"] = req.get_method()
        captured["headers"] = {k.lower(): v for k, v in req.header_items()}
        captured["body"] = req.data
        captured["timeout"] = timeout
        if http_error is not None:
            raise http_error
        return _FakeResp(json.dumps(payload).encode("utf-8"))

    monkeypatch.setattr("checkmax_phone_utils.client.urllib.request.urlopen", fake_urlopen)
    return captured


def test_health_no_auth(monkeypatch):
    cap = _patch_urlopen(monkeypatch, payload={"status": "ok", "pool_active": 87})
    client = CheckMaxClient(api_key="mxk_test")
    out = client.health()
    assert out["status"] == "ok"
    assert cap["url"].endswith("/v1/health")
    assert "x-api-key" not in cap["headers"]


def test_check_posts_phones_with_auth(monkeypatch):
    cap = _patch_urlopen(
        monkeypatch,
        payload=[{"phone": "79001234567", "status": "registered",
                  "first_name": "Ivan", "last_name": "Petrov"}],
    )
    client = CheckMaxClient(api_key="mxk_secret")
    out = client.check(["79001234567"])
    assert out[0]["status"] == "registered"
    assert cap["method"] == "POST"
    assert cap["url"].endswith("/v1/check")
    assert cap["headers"]["x-api-key"] == "mxk_secret"
    assert json.loads(cap["body"]) == {"phones": ["79001234567"]}


def test_balance_parsed(monkeypatch):
    _patch_urlopen(monkeypatch, payload={"balance": "55.82", "price_per_check": "0.0035"})
    client = CheckMaxClient(api_key="mxk_test")
    assert client.balance()["balance"] == "55.82"


def test_401_raises_auth_error(monkeypatch):
    err = urllib.error.HTTPError("u", 401, "Unauthorized", {}, io.BytesIO(b"bad key"))
    _patch_urlopen(monkeypatch, http_error=err)
    client = CheckMaxClient(api_key="mxk_bad")
    with pytest.raises(AuthError):
        client.balance()


def test_402_raises_insufficient_balance(monkeypatch):
    err = urllib.error.HTTPError("u", 402, "Payment Required", {}, io.BytesIO(b"low"))
    _patch_urlopen(monkeypatch, http_error=err)
    client = CheckMaxClient(api_key="mxk_ok")
    with pytest.raises(InsufficientBalanceError):
        client.check(["79001234567"])


def test_500_raises_api_error_with_status(monkeypatch):
    err = urllib.error.HTTPError("u", 500, "Server Error", {}, io.BytesIO(b"boom"))
    _patch_urlopen(monkeypatch, http_error=err)
    client = CheckMaxClient(api_key="mxk_ok")
    with pytest.raises(APIError) as ei:
        client.health()
    assert ei.value.status_code == 500
