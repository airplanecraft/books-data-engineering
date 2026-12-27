"""Build a two-field training file and its controlled sidecars.
Book: Chapter 17, section 17.3
Run: python ch17/run.py
"""
import argparse
from collections import Counter
import json
from pathlib import Path
from files import HERE, OUT, PARENT, SUP, digest, inventory, read, verify, write
from screening import instant, reason, stamp


def build(parent, supplement):
    upstream = verify(parent, PARENT, "ch16-v1", "ch15+policy")
    policy = verify(supplement, SUP, "ch17-policy-v1", "training-desk")
    rows = read(parent / "candidates.json")
    frozen = {r["group_key"] for r in read(parent / "holdout.json")}
    refs = read(parent / "comparison.json")
    evaluations = read(parent / "eval.json")
    if frozen != {r["group_key"] for r in refs} or sorted(
            (r["group_key"], r["prompt"], r["completion"]) for r in refs) != sorted(
            (r["group_key"], r["input"]["question"], r["reviewer_reference"]) for r in evaluations):
        raise ValueError("incomplete holdout comparison")
    reviews = read(supplement / "decisions.json")
    decisions = {(r["candidate_sha256"], r["reference_sha256"]): r["decision"] for r in reviews}
    if len(decisions) != len(reviews) or set(decisions.values()) - {"distinct", "duplicate"}:
        raise ValueError("invalid pair review")
    by_turn = {r["turn_id"]: stamp(r) for r in rows}
    by_case = {r["case_id"]: stamp(dict(prompt=r["input"]["question"],
                                        completion=r["reviewer_reference"])) for r in evaluations}
    for r in reviews:
        if (by_turn.get(r["candidate"]) != r["candidate_sha256"]
                or by_case.get(r["reference"]) != r["reference_sha256"]):
            raise ValueError("pair review needs renewal")
    changes = read(supplement / "withdrawals.json")
    clock = instant(changes["as_of"])
    if clock < instant(read(parent / "lineage.json")["as_of"]):
        raise ValueError("current permission snapshot predates parent")
    groups, excluded, training, mapping = {}, [], [], []
    for row in sorted(rows, key=lambda r: r["turn_id"]):
        key = row["group_key"]
        grant = {k: row[k] for k in ("purpose", "granted_at", "revoked_at")}
        dates = [d for d in (grant["revoked_at"], changes["groups"].get(key)) if d]
        grant["revoked_at"] = min(dates, key=instant) if dates else None
        if groups.setdefault(key, grant) != grant:
            raise ValueError("conflicting group permission")
        why = reason(row, grant, clock, frozen, refs, decisions)
        if why:
            excluded.append(dict(turn_id=row["turn_id"], reason=why))
            continue
        training.append({k: row[k] for k in ("prompt", "completion")})
        mapping.append(dict(line=len(training), turn_id=row["turn_id"], group_key=key))
    if set(changes["groups"]) - groups.keys():
        raise ValueError("withdrawal group missing from candidates")
    payload = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in training).encode()
    hashed = digest(payload)
    lineage = dict(version="train-" + hashed, train_sha256=hashed, rows=mapping,
                   as_of=changes["as_of"], parents=upstream, policy=policy)
    counts = dict(Counter(r["reason"] for r in excluded))
    return payload, {"lineage.json": lineage, "permissions.json": dict(as_of=changes["as_of"], groups=groups),
                     "exclusions.json": dict(counts=counts, rows=excluded)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="parent", type=Path, default=HERE / "start/ch16")
    p.add_argument("--supplement", type=Path, default=HERE / "start/supplement")
    p.add_argument("--out", type=Path, default=HERE / "out")
    args = p.parse_args()
    payload, sidecars = build(args.parent, args.supplement)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "train.jsonl").write_bytes(payload)
    for name, data in sidecars.items():
        write(args.out / name, data)
    write(args.out / "manifest.json", inventory(args.out, OUT, "ch17-v1", "ch16+training-desk"))
    print("training lines:", len(payload.splitlines()))
    print("excluded:", sidecars["exclusions.json"]["counts"])


if __name__ == "__main__":
    main()
