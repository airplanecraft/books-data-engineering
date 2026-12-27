"""Check a published package and its desk-only evidence boundaries.
Book: Chapter 12, section 12.4
Run: python ch12/check.py
"""
import argparse
from pathlib import Path

from claims import ACTION
from files import HERE, OUT, read, verify


def check(out):
    verify(out, OUT, "ch12-v1", "ch11")
    facts = read(out/"facts.json")
    answers = {r["query_id"]: r for r in facts if r["kind"] == "business_answer"}
    seen = set()
    for r in facts:
        if r["kind"] == "business_answer":
            if r["status"] != ("withheld" if r["reason"] else "verified"):
                raise ValueError("answer disposition mismatch")
            continue
        q = answers[r["query_id"]]
        if r["kind"] != "claim_item" or q["status"] != "verified":
            raise ValueError("claim has no verified contract")
        if any(q[k] != r[k] for k in ("contract_key", "policy_id", "business_at", "cutoff")):
            raise ValueError("claim context differs")
        key = tuple(r[k] for k in ("case_id", "notice", "version", "item"))
        if key in seen or r["last_verified_at"] > min(q["business_at"], q["cutoff"]):
            raise ValueError("duplicate or late evidence")
        seen.add(key)
        if ACTION[r["status"]] != r["action"]:
            raise ValueError("task differs from evidence")
    if len(facts) != len(answers) + len(seen):
        raise ValueError("duplicate answer")
    line = read(out/"lineage.json")
    if line["customer_export"] is not False or line["role"] != "claims-desk":
        raise ValueError("disclosure scope differs")
    print(f"verified answers={len(answers)} claim_items={len(seen)} role={line['role']}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=HERE/"out")
    check(p.parse_args().out)
