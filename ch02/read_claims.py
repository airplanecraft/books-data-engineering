"""Read the original claims without changing their values.
Book: Chapter 2, section 2.4
Run: python ch02/read_claims.py
"""
# region: claims
import json
from datetime import datetime, timezone
from decimal import Decimal

path = "ch02/challenge/reimbursements.json"
with open(path, encoding="utf-8") as source:
    rows = json.load(source, parse_float=Decimal)

for row in rows:
    raw = row.get("received_at")
    if raw is not None:
        stamp = datetime.fromisoformat(raw)
        if stamp.utcoffset() is None:
            print(row["claim"], "offset unknown")
        else:
            print(row["claim"], stamp.astimezone(timezone.utc))
# endregion
