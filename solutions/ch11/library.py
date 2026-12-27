"""Find the borrowing limit under a backdated library rule change.
Book: Chapter 11, section 11.6
Run: python solutions/ch11/library.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch11"))
from evidence import contract

base = dict(policy_id="teen-card", valid_from="2026-11-01T00:00:00Z", valid_to=None,
            known_at="2026-11-01T09:00:00Z", revision=1, limit=4)
change = dict(base, known_at="2026-11-05T09:00:00Z", revision=2, limit=6)
query = dict(policy_id="teen-card", business_at="2026-11-04T12:00:00Z")
for cutoff in ["2026-11-04T12:00:00Z", "2026-11-05T09:00:00Z"]:
    row, reason = contract([base, change], dict(query, cutoff=cutoff))
    print(cutoff, row["limit"])
row, reason = contract([base, change, dict(change, limit=8)], dict(query, cutoff=cutoff))
print(reason)
