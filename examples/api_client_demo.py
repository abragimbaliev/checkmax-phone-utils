"""Demonstrate the CheckMaxApp REST client.

Format-validation runs locally (no key needed). The live API calls run only
if a CHECKMAX_API_KEY environment variable is set — get one from the
CheckMaxApp Telegram bot. Full docs: https://checkmaxapp.com/api

Run:
    python examples/api_client_demo.py
"""

from __future__ import annotations

import os

from checkmax_phone_utils import CheckMaxClient, AuthError, normalize


def main() -> None:
    raw_numbers = [
        "+7 (916) 123-45-67",
        "+1 415 555 2671",
        "+44 20 7946 0958",
    ]
    normalized = [n for n in (normalize(r) for r in raw_numbers) if n]
    print(f"Normalized inputs (local, no API): {normalized}\n")

    api_key = os.environ.get("CHECKMAX_API_KEY")
    if not api_key:
        print("Set CHECKMAX_API_KEY to run the live API calls.")
        print("Get a key from the CheckMaxApp Telegram bot — https://checkmaxapp.com/api")
        return

    client = CheckMaxClient(api_key=api_key)

    print("Service health:", client.health())
    print("Account balance:", client.balance())

    try:
        results = client.check([n.lstrip("+") for n in normalized])
        print("\nVerification results:")
        for r in results:
            name = " ".join(filter(None, [r.get("first_name"), r.get("last_name")]))
            print(f"  {r['phone']}: {r['status']}" + (f" — {name}" if name else ""))
    except AuthError:
        print("Invalid API key. Rotate it via the Telegram bot.")


if __name__ == "__main__":
    main()
