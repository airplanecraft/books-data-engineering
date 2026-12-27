"""Reconstruct policy terms and audit adjacent intervals.
Book: Chapter 8, section 8.3
Run: python ch08/run.py
"""
from collections import defaultdict
from datetime import datetime


def instant(value):
    point = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    if point.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise ValueError("expected whole seconds in UTC")
    return value


# region: contains
def active(rows, policy, when):
    instant(when)
    return [row for row in rows if row["policy_id"] == policy
            and row["valid_from"] <= when
            and (row["valid_to"] is None or when < row["valid_to"])]
# endregion


def audit(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["policy_id"]].append(row)
    errors = []
    for policy, versions in sorted(groups.items()):
        ordered = sorted(versions, key=lambda r: r["valid_from"])
        for i, row in enumerate(ordered):
            start, end = instant(row["valid_from"]), row["valid_to"]
            if end is not None and instant(end) <= start:
                errors.append(f"{policy} empty or reversed interval at {start}")
            if i:
                prior = ordered[i - 1]["valid_to"]
                if prior is None or prior > start:
                    errors.append(f"{policy} overlap at {start}")
                elif prior < start:
                    errors.append(f"{policy} gap from {prior} to {start}")
    return errors


def derive(accepted):
    policies = [r for r in accepted if r["type"] == "policy"]
    facts = [r for r in accepted if r["type"] in {"application", "payment", "refund"}]
    changes = defaultdict(list)
    for row in accepted:
        if row["type"] in {"policy", "endorsement"}:
            changes[row["policy_id"]].append(row)
    history = []
    for policy, events in sorted(changes.items()):
        versions = sorted(events, key=lambda r: r["effective_at"])
        previous = None
        for i, row in enumerate(versions):
            start = instant(row["effective_at"])
            if row["type"] != ("policy" if i == 0 else "endorsement"):
                raise ValueError(f"{policy} missing or duplicate opening record")
            if previous and row["prior_term_key"] != previous["term_key"]:
                raise ValueError(f"{policy} unexpected prior term")
            end = versions[i+1]["effective_at"] if i+1 < len(versions) else None
            history.append(dict(policy_id=policy, valid_from=start, valid_to=end,
                                term_key=row["term_key"], coverage_cents=row["coverage_cents"],
                                source_id=row["id"], version_key=f"{policy}/{row['term_key']}"))
            previous = row
    errors = audit(history)
    if errors or len({r["version_key"] for r in history}) != len(history):
        raise ValueError("invalid history: " + ", ".join(errors))
    return {"facts.json": facts, "policies.json": policies, "history.json": history}
