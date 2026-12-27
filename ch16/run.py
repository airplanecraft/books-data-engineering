"""Build a versioned internal evaluation and comparison package.
Book: Chapter 16, section 16.4
Run: python ch16/run.py
"""
import argparse
from pathlib import Path

from files import HERE, OUT, PARENT, SUP, manifest, read, verify, write
from rules import digest, example, inspect, make_case


def build(parent, policy_folder):
    verify(parent, PARENT, "ch15-v1", "ch12+ch14")
    verify(policy_folder, SUP, "ch16-policy-v1", "desk-policy")
    policy = read(policy_folder/"policy.json")
    features, reviews, groups = [read(parent/(name+".json")) for name in ("features","review","groups")]
    ids = [f["turn_id"] for f in features]
    if len(set(ids)) != len(ids) or any([r["turn_id"] for r in rows] != ids for rows in (reviews, groups)):
        raise ValueError("misaligned turns")
    cutoff = read(parent/"lineage.json")["as_of"]
    frozen = set(policy["reserve_groups"])
    for f,g in zip(features,groups):
        if g["holdout"] or f["prediction_time"] >= policy["time_boundary"]:
            frozen.add(g["group_id"])
    def key(group):
        return digest("desk-104/group/" + group)
    cards = {c["turn_id"]: c for c in read(parent/"cards.json")}
    grant = policy["evaluation_grant"]
    eval_permitted = (grant["purpose"] == "internal-quality-evaluation" and grant["role"] == "quality-desk"
                      and grant["granted_at"] <= cutoff and (not grant["revoked_at"] or grant["revoked_at"] > cutoff))
    categories = dict(routine=0, complaint=0, insufficient_evidence=0, handoff=0)
    cases, candidates, comparison, checks, exclusions = [], [], [], [], []
    for f,r,g in zip(features,reviews,groups):
        reasons = []
        if f["role"] != g["role"] or g["role"] != policy["case_role"]:
            reasons.append("audience")
        if not r["mature"] or not r["observed_at"] or r["observed_at"] > cutoff or not r["reference"]:
            reasons.append("unreviewed")
        if g["granted_at"] > cutoff or (g["revoked_at"] and g["revoked_at"] <= cutoff):
            reasons.append("inactive permission")
        if reasons:
            exclusions.append(dict(turn_id=f["turn_id"], reasons=reasons))
            continue
        common = dict(group_key=key(g["group_id"]), prompt=f["question"], completion=r["reference"])
        if g["group_id"] in frozen and eval_permitted and f["turn_id"] in grant["authorized_turns"]:
            case = make_case(f,r,common["group_key"])
            cases.append(case)
            limited = bool(case["limitation"])
            handoff = bool(cards[f["turn_id"]].get("handoff"))
            categories["handoff"] += int(handoff)
            categories["complaint"] += int(r["complaint"])
            categories["insufficient_evidence"] += int(limited)
            categories["routine"] += int(not (handoff or limited or r["complaint"]))
            comparison.append(dict(**common,prompt_sha256=digest(common["prompt"]),
                                   completion_sha256=digest(common["completion"])))
            for path in case["allowed_paths"]:
                reasons = inspect(case,dict(example(case),path=path))
                checks.append(dict(case_id=case["case_id"], path=path, reasons=reasons))
        if r["disposition"] == "supported" and g["purpose"] == policy["training_purpose"]:
            candidates.append(dict(**common,turn_id=f["turn_id"],role=g["role"],purpose=g["purpose"],
                                   granted_at=g["granted_at"],revoked_at=g["revoked_at"],reviewed_at=r["observed_at"]))
    coverage = dict(input_turns=len(ids), evaluated=len(cases), candidate_rows=len(candidates),
                    frozen_groups=len(frozen), limitations=sum(bool(c["limitation"]) for c in cases),
                    categories=categories, excluded=exclusions)
    lineage = dict(as_of=cutoff, role="quality-desk", customer_export=False,
                   training_text_fields=["prompt","completion"], time_boundary=policy["time_boundary"],
                   parents=read(parent/"manifest.json")["files"], policy=read(policy_folder/"manifest.json")["files"])
    return dict(eval=cases, holdout=[dict(group_key=k) for k in sorted(map(key,frozen))],
                comparison=comparison,candidates=candidates,checks=checks,coverage=coverage,lineage=lineage)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="parent", type=Path, default=HERE/"start/ch15")
    parser.add_argument("--policy", type=Path, default=HERE/"start/supplement")
    parser.add_argument("--out", type=Path, default=HERE/"out")
    args = parser.parse_args()
    result = build(args.parent,args.policy)
    args.out.mkdir(parents=True,exist_ok=True)
    for name,value in result.items():
        write(args.out/(name+".json"),value)
    write(args.out/"manifest.json",manifest(args.out, OUT,"ch16-v1","ch15+policy"))
    print(f"evaluated={len(result['eval'])} frozen_groups={len(result['holdout'])} candidates={len(result['candidates'])}")


if __name__ == "__main__":
    main()
