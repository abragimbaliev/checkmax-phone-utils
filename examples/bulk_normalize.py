"""Bulk-normalize phones from a CSV file.

Reads a CSV with a ``phone`` column and writes a new CSV with two extra
columns: ``e164`` (normalized form) and ``valid`` (boolean).

Run:
    python examples/bulk_normalize.py input.csv output.csv [region]
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from checkmax_phone_utils import normalize


def bulk_normalize(
    src: Path,
    dst: Path,
    default_region: str = "RU",
) -> tuple[int, int]:
    """Normalize all phones in ``src`` and write the result to ``dst``.

    Returns:
        ``(total_rows, valid_rows)`` count.
    """
    total = 0
    valid = 0

    with src.open("r", encoding="utf-8", newline="") as fin, dst.open(
        "w", encoding="utf-8", newline=""
    ) as fout:
        reader = csv.DictReader(fin)
        if not reader.fieldnames or "phone" not in reader.fieldnames:
            raise ValueError("Input CSV must contain a 'phone' column")

        fieldnames = list(reader.fieldnames) + ["e164", "valid"]
        writer = csv.DictWriter(fout, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            total += 1
            e164 = normalize(row["phone"], default_region=default_region)
            row["e164"] = e164 or ""
            row["valid"] = "true" if e164 else "false"
            if e164:
                valid += 1
            writer.writerow(row)

    return total, valid


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    region = sys.argv[3] if len(sys.argv) > 3 else "RU"

    total, valid = bulk_normalize(src, dst, default_region=region)
    print(f"Processed {total} rows. Valid: {valid}. Invalid: {total - valid}.")
    print(f"Wrote {dst}")


if __name__ == "__main__":
    main()
