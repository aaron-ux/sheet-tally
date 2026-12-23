import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def parse_sheet(file_path: Path) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)

    with file_path.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing headers.")

        # Normalize column names
        headers = {h.strip().lower(): h for h in reader.fieldnames if h}
        item_col = headers.get("item") or headers.get("type")
        qty_col = headers.get("qty") or headers.get("quantity")

        if not item_col or not qty_col:
            raise ValueError(
                "CSV must contain 'item' (or 'type') and 'qty' (or 'quantity') columns."
            )

        for row in reader:
            item = (row.get(item_col) or "").strip()
            raw_qty = (row.get(qty_col) or "").strip()

            if not item or not raw_qty:
                continue

            try:
                qty = int(float(raw_qty))
            except ValueError:
                continue

            totals[item] += qty

    return dict(totals)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Tally item quantities from a field survey CSV export."
    )
    parser.add_argument("csv_file", type=Path, help="Path to the input CSV file")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output totals as JSON instead of plain text",
    )
    args = parser.parse_args()

    if not args.csv_file.exists():
        raise SystemExit(f"Error: file not found: {args.csv_file}")

    totals = parse_sheet(args.csv_file)

    if args.json:
        print(json.dumps(totals, indent=2))
        return

    if not totals:
        print("No valid items found.")
        return

    print(f"{'Item':<16} {'Total':>6}")
    print("-" * 23)
    for item, qty in totals.items():
        print(f"{item:<16} {qty:>6}")
    print("-" * 23)
    print(f"{'Grand Total':<16} {sum(totals.values()):>6}")


if __name__ == "__main__":
    main()