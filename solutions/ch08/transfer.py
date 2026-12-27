"""Change the transfer date and expose inconsistent district assignments.
Book: Chapter 8, section 8.6
Run: python solutions/ch08/transfer.py
"""
import json
from districts import DATA, totals


if __name__ == "__main__":
    data = json.loads(DATA.read_text())
    old, new = data["assignments"][:2]
    new["start"] = "2026-11-02"
    try:
        totals(data)
    except ValueError as problem:
        print("gap", problem)
    old["end"] = "2026-11-03"
    try:
        totals(data, "2026-11-02")
    except ValueError as problem:
        print("overlap", problem)
    old["end"] = new["start"]
    print("corrected", totals(data), totals(data, "2026-11-02"))
