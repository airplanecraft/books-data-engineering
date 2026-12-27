"""Identify both incompatible messages and record the last safe delivery.
Book: Chapter 9, section 9.4
Run: python solutions/ch09/conflict.py
"""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
rows = json.loads((root / "ch09/practice/conflict.json").read_text())
versions = {}
for position, row in enumerate(rows, 1):
    version = (row["case_id"], row["leg"], row["rev"])
    previous = versions.get(version)
    if previous is not None and previous["status"] != row["status"]:
        print("last safe delivery:", position - 1)
        print(version, previous["event_id"], previous["status"], row["event_id"], row["status"])
        break
    versions.setdefault(version, row)
