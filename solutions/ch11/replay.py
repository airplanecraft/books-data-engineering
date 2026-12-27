"""Replay a query at the instant before and at a correction's arrival.
Book: Chapter 11, section 11.6
Run: python solutions/ch11/replay.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch11"))
from files import HERE, read
from evidence import answer, revisions


def inputs():
    extra = HERE/"start/supplement"
    data = read(HERE/"start/upstream/asof.json")
    rows = revisions(data, read(extra/"registry.json"), read(extra/"amendments.json"))
    return data, rows, read(extra/"ledger.json"), read(extra/"queries.json")


if __name__ == "__main__":
    data, rows, ledger, queries = inputs()
    for instant in ("10:03:59", "10:04:00"):
        q = dict(queries[2], cutoff="2026-11-05T" + instant + "Z")
        r = answer(data, rows, ledger, q)
        print(instant, r["contract_key"], r["premium_cents"], r["renewal_status"])
