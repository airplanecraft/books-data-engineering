"""Compare distinct arrivals with the number of delivered entries.
Book: Chapter 6, section 6.6
Run: python solutions/ch06/retry.py
"""
import json
from pathlib import Path

folder = Path(__file__).resolve().parents[2] / "ch06/challenge/retry"
events = []
for page in sorted(folder.glob("page-*.json")):
    events.extend(json.loads(page.read_bytes())["events"])
positions = [event["position"] for event in events]
print("positions", *positions)
print("distinct", len(set(positions)), "identical repeat", events[0] == events[1])
