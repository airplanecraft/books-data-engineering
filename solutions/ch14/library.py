"""Resolve a library notice at two evidence cutoffs.
Book: Chapter 14, section 14.6
Run: python solutions/ch14/library.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch14"))
from retrieve import retrieve


def lookup(cutoff):
    text = "Equipment loans renew for seven days."
    row = dict(chunk_id="library-rule/v2/p1/0:37", doc_id="library-rule", version=2,
               kind="contract", roles=["member"], contract_key="L-7/r2", text=text,
               page=1, start=0, end=len(text), known_at="2026-11-05T10:04:00Z",
               valid_from="2026-11-01T00:00:00Z", valid_to=None, vector=[0, 1])
    query = dict(query_id="renew", kind="contract", contract_key="L-7/r2", role="member",
                 business_at="2026-11-05T10:00:00Z", cutoff=cutoff,
                 question="How long can I extend my loan?", vector=[0, 1], k=1)
    return retrieve([row], query, set())


if __name__ == "__main__":
    for cutoff in ("2026-11-05T10:03:00Z", "2026-11-05T10:04:00Z"):
        result = lookup(cutoff)
        print(cutoff, result["reason"] or result["hits"][0]["chunk_id"])
