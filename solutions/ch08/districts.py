"""Group sales using either the sale date or a specified report date.
Book: Chapter 8, section 8.6
Run: python solutions/ch08/districts.py
"""
import argparse
import json
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "ch08/practice/stores.json"


def totals(data, report_day=None):
    sums = Counter()
    for sale in data["sales"]:
        when = report_day or sale["day"]
        matches = [a for a in data["assignments"] if a["store"] == sale["store"]
                   and a["start"] <= when and (a["end"] is None or when < a["end"])]
        if len(matches) != 1:
            raise ValueError(f"{sale['id']}: {len(matches)} assignments")
        sums[matches[0]["district"]] += sale["cents"]
    return dict(sorted(sums.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path, default=DATA)
    args = parser.parse_args()
    data = json.loads(args.file.read_text())
    print("at sale", totals(data))
    print("on 2026-11-02", totals(data, "2026-11-02"))
