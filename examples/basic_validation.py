"""Basic validation example for checkmax-phone-utils.

Run:
    python examples/basic_validation.py
"""

from __future__ import annotations

from checkmax_phone_utils import detect_region, is_mobile, validate_e164


SAMPLES = [
    "+7 (916) 123-45-67",
    "8 916 123-45-67",
    "+1 415 555 2671",
    "+44 20 7946 0958",
    "not a phone",
    "",
]


def main() -> None:
    for raw in SAMPLES:
        ok, e164 = validate_e164(raw, region="RU")
        if ok and e164:
            print(
                f"{raw!r:35} -> valid -> {e164:<16} "
                f"region={detect_region(e164)} mobile={is_mobile(e164)}"
            )
        else:
            print(f"{raw!r:35} -> INVALID")


if __name__ == "__main__":
    main()
