"""Compare candidate keys and reject duplicate invoice lines.
Book: Chapter 3, section 3.2
Run: python solutions/ch03/invoices.py
"""
import argparse
import csv
from pathlib import Path

sample = Path(__file__).resolve().parents[2] / "ch03/start/supplement/invoice_lines.csv"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", nargs="?", type=Path, default=sample)
with parser.parse_args().source.open(encoding="utf-8", newline="") as stream:
    rows = list(csv.DictReader(stream))

for field in ("invoice_id", "line_number"):
    seen = set()
    for row in rows:
        value = row[field]
        if value in seen:
            print("repeat", (value,))
            break
        seen.add(value)

items = {}
for row in rows:
    key = (row["invoice_id"], row["line_number"])
    item = row["item"]
    if key in items:
        if items[key] == item:
            detail = f"repeated item: {item!r}"
        else:
            detail = f"conflicting items: {items[key]!r} and {item!r}; verify the source"
        parser.exit(1, f"duplicate invoice line {key}: {detail}\n")
    items[key] = item
print("unique rows", len(items))
print("Changing the item still describes the same invoice line. Verify which item belongs there.")
