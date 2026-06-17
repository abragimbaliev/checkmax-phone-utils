"""checkmax-phone-utils — Phone validation utilities + CheckMaxApp API client.

Companion library to CheckMaxApp (https://checkmaxapp.com), a phone
validation service for the MAX messenger. Format-validate numbers locally
(E.164, libphonenumber), and verify messenger registration via the official
REST API.

Public API:
    validate_e164  — format-validate a raw phone string and return E.164.
    is_mobile      — check whether an E.164 number is mobile.
    detect_region  — guess the ISO region of a raw phone string.
    normalize      — convert any input to canonical E.164 form or None.
    clean          — strip non-digit characters (preserving leading +).
    CheckMaxClient — client for the CheckMaxApp REST API (registration check).

Example:
    >>> from checkmax_phone_utils import normalize, validate_e164
    >>> normalize("+7 (916) 123-45-67")
    '+79161234567'
    >>> validate_e164("89161234567", region="RU")
    (True, '+79161234567')
"""

from checkmax_phone_utils.client import CheckMaxClient
from checkmax_phone_utils.exceptions import (
    CheckMaxError,
    InvalidPhoneNumberError,
    APIError,
    AuthError,
    InsufficientBalanceError,
    APINotAvailableError,
)
from checkmax_phone_utils.normalizer import clean, normalize
from checkmax_phone_utils.validator import (
    detect_region,
    is_mobile,
    validate_e164,
)

__version__ = "0.2.0"

__all__ = [
    "__version__",
    "validate_e164",
    "is_mobile",
    "detect_region",
    "normalize",
    "clean",
    "CheckMaxClient",
    "CheckMaxError",
    "InvalidPhoneNumberError",
    "APIError",
    "AuthError",
    "InsufficientBalanceError",
    "APINotAvailableError",
]
