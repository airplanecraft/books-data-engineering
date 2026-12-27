"""Verify package integrity and replay the answers against the fixed judgments.
Book: Chapter 14, section 14.4
Run: python ch14/check.py
"""
import argparse
from pathlib import Path
from files import HERE, OUT, read, verify
from retrieve import retrieve
from run import metrics


def check(folder):
    verify(folder, OUT, "ch14-v1", "ch13")
    cases = read(folder/"queries.json")
    rows = read(folder/"corpus.json")
    revoked = {(r["doc_id"], r["version"]) for r in read(folder/"lineage.json")["withdrawals"]}
    if any((r["doc_id"], r["version"]) in revoked for r in rows):
        raise ValueError("withdrawn source in corpus")
    results = [retrieve(rows, q, revoked) for q in cases]
    report = metrics(cases, results)
    if results != read(folder/"results.json") or report != read(folder/"metrics.json"):
        raise ValueError("replay mismatch")
    if report["forbidden_appearances"] or report["hybrid_hits"] != report["permitted"]:
        raise ValueError("unexpected evidence")
    if report["refusals"] != sum(q["should_refuse"] for q in cases):
        raise ValueError("refusal mismatch")
    print(f"verified {len(rows)} passages and {len(cases)} queries")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    check(parser.parse_args().out)
