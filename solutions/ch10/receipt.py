"""Trace the dated refund back to its timing sources.
Book: Chapter 10, section 10.1
Run: python solutions/ch10/receipt.py
"""
import json
import sys
from pathlib import Path

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]/"ch10/out"
lineage = json.loads((out/"lineage.json").read_text())
print(lineage["run"], lineage["rule"])
for source in lineage["parents"]["asof.json"]:
    print(source, lineage["inputs"][source][:12])

refunds = json.loads((out/"asof.json").read_text())["refunds"]
for row in refunds:
    if row["event_id"] == "103":
        print("B revision", row["rev"], "arrived_at", row["known_at"])
