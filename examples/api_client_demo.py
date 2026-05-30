"""Demonstrate the CheckMaxApp client surface.

NOTE: The CheckMaxApp public REST API is not yet released. This example
shows the *intended* client surface; current responses are stubs that
say so. Request access at https://checkmaxapp.com/api.

Run:
    python examples/api_client_demo.py
"""

from __future__ import annotations

from checkmax_phone_utils import CheckMaxClient, normalize


def main() -> None:
    raw_numbers = [
        "+7 (916) 123-45-67",
        "+1 415 555 2671",
        "+44 20 7946 0958",
    ]

    normalized = [normalize(r) for r in raw_numbers if normalize(r)]
    print(f"Normalized inputs: {normalized}\n")

    client = CheckMaxClient(api_key="REPLACE_WHEN_API_LIVE")

    print("Single-number call:")
    print(client.check_number(normalized[0]))
    print()

    print("Batch call:")
    for result in client.check_batch(normalized):
        print(f"  {result['phone']}: {result['status']}")
    print()

    print("Once the API is public, responses will include a 'registered' boolean.")
    print("Request access at https://checkmaxapp.com/api")


if __name__ == "__main__":
    main()
