"""Read the status of each affected copy after the team transfer.
Book: Chapter 10, section 10.4
Run: python solutions/ch10/transfer.py
"""
import json
import sys
from pathlib import Path

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]/"ch10/work/changed"
views = json.loads((out/"views.json").read_text())
print("case-work blocked:", "agent/case-work" not in views)
print("review remains:", "quality/review" in views)
for row in json.loads((out/"copies.json").read_text()):
    if row["disposition"] != "retain":
        print(row["copy"], row["disposition"])
