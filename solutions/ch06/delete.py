"""Reconcile an explicit removal with the two original receipt rows.
Book: Chapter 6, section 6.6
Run: python solutions/ch06/delete.py
"""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "ch06"
event = json.loads((root / "challenge/delete/page-3.json").read_bytes())["events"][0]
with (root / "start/receipts.csv").open(newline="") as file:
    for row in csv.DictReader(file):
        match = (row["order_id"], row["leg"]) == (event["order_id"], event["leg"])
        result = "remove" if match and event["operation"] == "delete" else "retain"
        print(row["order_id"], row["leg"], row["amount_cents"], result)
