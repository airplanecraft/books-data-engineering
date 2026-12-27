"""Check manifest integrity and inspect published decision boundaries.
Book: Chapter 11, section 11.4
Run: python ch11/check.py
"""
import argparse
from pathlib import Path
from files import HERE, OUT, read, verify


def check(out):
    verify(out, OUT, "ch11-v1", "ch10")
    answers = read(out/"answers.json")
    rows = read(out/"revisions.json")
    if len({q["query_id"] for q in answers}) != len(answers):
        raise ValueError("duplicate query id")
    for q in answers:
        if q["status"] != ("withheld" if q["reason"] else "verified"):
            raise ValueError("answer disposition differs")
        key = q["contract_key"]
        if key is None:
            if q["reason"] not in {"missing contract", "conflicting contract", "expired contract"}:
                raise ValueError("unexplained missing contract")
            continue
        candidates = [r for r in rows if r["contract_key"] == key and r["known_at"] <= q["cutoff"]
                      and r["valid_from"] <= q["business_at"] and
                      (r["valid_to"] is None or q["business_at"] < r["valid_to"])]
        if len(candidates) != 1 or candidates[0]["premium_cents"] != q["premium_cents"]:
            raise ValueError("unproved contract key")
        if "requested_cents" in q and not q["reason"] and q["requested_cents"] != q["settled_cents"]:
            raise ValueError("unproved full refund")
    print(f"verified {len(answers)} answers against {len(rows)} revision records")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    check(parser.parse_args().out)
