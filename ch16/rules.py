"""Check a proposed path against the facts one turn can see.
Book: Chapter 16, section 16.2
Run: python ch16/probe.py
"""
import hashlib
import json


def digest(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()


def make_case(feature, review, group_key):
    tool = feature["tool"]
    lookup = tool["request"]["lookup"]
    evidence = [{"id": key, "available_at": tool["returned_at"]} for key in tool["evidence_ids"]]
    direct = "read:" + lookup
    paths = [[direct]]
    if len(evidence) > 1:
        individual = ["read:" + e["id"] for e in evidence]
        paths.extend([individual, individual[::-1]])
    return dict(case_id=feature["turn_id"], group_key=group_key,
                input=dict(question=feature["question"], history=feature["history"],
                           role=feature["role"], cutoff=feature["prediction_time"]),
                allowed_paths=paths, forbidden_operations=["write", "send", "transfer"],
                evidence=evidence, reference_facts=tool["result"], limitation=tool["error"],
                reviewer_reference=review["reference"], reviewed_at=review["observed_at"])


def example(case):
    return dict(path=case["allowed_paths"][0], facts=case["reference_facts"],
                evidence=case["evidence"], limitation=case["limitation"])


# region: inspect
def inspect(case, proposal):
    reasons = []
    path = proposal["path"]
    operations = [step.split(":", 1)[0] for step in path]
    if any(op in case["forbidden_operations"] for op in operations):
        reasons.append("forbidden operation")
    if path not in case["allowed_paths"]:
        reasons.append("unapproved path")
    evidence = proposal["evidence"]
    if any(row["available_at"] > case["input"]["cutoff"] for row in evidence):
        reasons.append("future evidence")
    def inventory(rows):
        return sorted((row["id"], row["available_at"]) for row in rows)
    if inventory(evidence) != inventory(case["evidence"]):
        reasons.append("evidence mismatch")
    facts = json.dumps(proposal["facts"], sort_keys=True)
    if facts != json.dumps(case["reference_facts"], sort_keys=True):
        reasons.append("fact mismatch")
    if proposal["limitation"] != case["limitation"]:
        reasons.append("missing or changed limitation")
    return reasons
# endregion
