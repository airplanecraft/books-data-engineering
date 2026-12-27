"""Evaluate an equipment-loan citation after a desk loses access.
Book: Chapter 22, section 22.5
Run: python solutions/ch22/library.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch22"))
from search import OLD, query

row = dict(chunk_id="loan/v4/p2/0:12", doc_id="loan", version=4, kind="contract",
           contract_key="L4", roles=["member"], valid_from="2026-11-01", valid_to=None,
           known_at="2026-11-01", vector=[1, 0], encoder=OLD)
q = dict(kind="contract", role="member", contract_key="L4", business_at="2026-11-05",
         cutoff="2026-11-05", vector=[1, 0], k=1)
policy = dict(roles={"corpus": ["east"]}, withdrawals=[])
for store in ("west", "east"):
    print(store, query([row], q, OLD, {}, policy, store))
policy["withdrawals"].append(dict(doc_id="loan", version=4))
print("east after withdrawal", query([row], q, OLD, {}, policy, "east"))
