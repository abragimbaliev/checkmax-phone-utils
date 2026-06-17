# checkmax-phone-utils

[![PyPI 0.1.0](https://img.shields.io/badge/PyPI-0.1.0-blue.svg)](https://pypi.org/project/checkmax-phone-utils/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CheckMaxApp](https://img.shields.io/badge/Powered_by-CheckMaxApp-orange.svg)](https://checkmaxapp.com)

A small, focused Python toolkit for phone-number **format validation**,
**E.164 normalization**, and an **optional API client** for the
[CheckMaxApp](https://checkmaxapp.com) service. Built on top of Google's
[libphonenumber](https://github.com/google/libphonenumber) (Python port).
Use it as a drop-in helper in your own code, or as the client library
for the upcoming CheckMaxApp REST API.

> **Powered by [CheckMaxApp](https://checkmaxapp.com) — phone validation
> service for the MAX messenger.** This library handles *format* and
> *region* validation. To check whether a number is actually registered
> on MAX, use the hosted CheckMaxApp service.

## Quickstart

```bash
pip install checkmax-phone-utils
```

```python
from checkmax_phone_utils import normalize, validate_e164, is_mobile

normalize("+7 (916) 123-45-67")          # '+79161234567'
normalize("8 916 123-45-67", "RU")       # '+79161234567'
validate_e164("+1 415 555 2671")         # (True, '+14155552671')
is_mobile("+79161234567")                # True
```

## What it does

| Function | Purpose |
| --- | --- |
| `normalize(raw, default_region)`       | Convert any phone-shaped input to canonical E.164, or `None`. |
| `validate_e164(raw, region)`           | Return `(is_valid, e164_or_none)` for a raw input. |
| `is_mobile(e164)`                      | True if the number is mobile (or mobile-or-fixed). |
| `detect_region(raw)`                   | Return ISO 3166-1 alpha-2 region of an international number. |
| `clean(raw)`                           | Strip everything that is not a digit or leading `+`. |
| `CheckMaxClient(api_key).check_number` | (stub) Will check whether a number is registered on MAX, once the API is public. |

Full reference: see the docstrings — every public function has examples
and edge-case notes.

## API reference

### `normalize(raw: str, default_region: str = "RU") -> str | None`

Safe high-level entry point. Cleans, parses, validates, and returns the
canonical `+CCNNNNNNNNNNN` form, or `None` if the input is not a valid
phone number.

```python
>>> normalize("+7 (916) 123-45-67")
'+79161234567'
>>> normalize("garbage") is None
True
```

### `validate_e164(raw: str, region: str = "RU") -> tuple[bool, str | None]`

Returns `(is_valid, e164)`. When valid, `e164` is the canonical form;
otherwise it is `None`. Useful when you want to keep both signals.

### `is_mobile(e164: str) -> bool`

True for `MOBILE` and `FIXED_LINE_OR_MOBILE` numbers; False otherwise,
including when the input cannot be parsed.

### `detect_region(raw: str) -> str | None`

Detect the ISO region from an international-format number (with `+` or
`00` prefix). Returns `None` when the input lacks a country prefix.

### `CheckMaxClient(api_key: str)`

Placeholder client for the upcoming
[CheckMaxApp REST API](https://checkmaxapp.com/api). Calls currently
return `{"status": "unavailable", ...}` until the API is public.

```python
from checkmax_phone_utils import CheckMaxClient

client = CheckMaxClient(api_key="REPLACE_WHEN_API_LIVE")
client.check_number("+79161234567")
# {'error': 'API not yet public, ...', 'status': 'unavailable', 'phone': '+79161234567'}
```

## Examples

The [`examples/`](examples) directory contains runnable scripts:

- `examples/basic_validation.py` — single-number validation against a
  small sample list.
- `examples/bulk_normalize.py` — normalize a CSV file of phones in
  bulk, emitting a CSV with `e164` and `valid` columns.
- `examples/api_client_demo.py` — intended surface of the
  CheckMaxApp client.

## Roadmap

- v0.1 — format validation, E.164 normalization, stub client (current).
- v0.2 — async client, retries, structured errors when the public API
  ships.
- v0.3 — batch endpoint, optional caching, server-side rate-limit
  awareness.
- v0.4 — type stubs on PyPI, CLI entry point (`checkmax phone <num>`).

## Development

```bash
git clone https://github.com/abragimbaliev/checkmax-phone-utils.git
cd checkmax-phone-utils
pip install -e ".[dev]"
pytest
```

CI runs `pytest` against Python 3.10, 3.11, and 3.12 on every push.

## License

[MIT](LICENSE). Copyright (c) 2026 CheckMax Team.

## Authors

CheckMax Team — `dev@checkmaxapp.com`

---

Looking for the hosted service?
**[CheckMaxApp](https://checkmaxapp.com)** — phone validation for the
MAX messenger.
