"""Check desk access and training rights at switch time.
Book: Chapter 19, section 19.4
Run: python ch19/run.py
"""
from copy import deepcopy
from intake import NAMES, digest, put, read


def authorized(policy, role, name):
    return role in policy["roles"].get(name, [])


def inspect(data, mapping, policy, role):
    reasons = []
    for name in NAMES:
        if not authorized(policy, role, name):
            reasons.append(f"{name}: role {role} denied")
    retired = {(r["doc_id"], r["version"]) for r in policy["withdrawals"]}
    for row in data["corpus"]:
        if (row["doc_id"], row["version"]) in retired:
            reasons.append("corpus: withdrawn document")
    if len(data["train"]) != len(mapping):
        reasons.append("train: incomplete line mapping")
    for row in mapping:
        grant = policy["groups"].get(row["group_key"], {})
        if (grant.get("purpose") != "supervised-training" or not grant.get("granted_at")
                or grant["granted_at"] > policy["clock"]
                or (grant.get("revoked_at") and grant["revoked_at"] <= policy["clock"])):
            reasons.append("train: denied " + row["turn_id"])
    return reasons


def revise(data, mapping, p1, withdrawal):
    p2 = deepcopy(p1)
    p2.update(version="access-v2", clock=withdrawal["clock"])
    p2["roles"] = {name: ["new-store"] for name in NAMES}
    group = withdrawal["group_key"]
    p2["groups"][group]["revoked_at"] = p2["clock"]
    kept = [(row, link) for row, link in zip(data["train"], mapping, strict=True)
            if link["group_key"] != group]
    revised = dict(data, train=[row for row, _ in kept])
    links = [dict(link, line=i) for i, (_, link) in enumerate(kept, 1)]
    return revised, links, p2


def export(root, label, data, mapping):
    directory = root / "exports" / label
    for name in NAMES:
        path = directory / (name + (".jsonl" if name == "train" else ".json"))
        put(path, data[name])
        if read(path) != data[name]:
            raise ValueError("export round trip failed")
    sha = digest(directory / "train.jsonl")
    put(root / "controlled" / (label + ".json"),
        {"release": label, "version": "train-" + sha, "train_sha256": sha, "rows": mapping})


def read_table(connection, policy, role, name):
    if name not in NAMES or not authorized(policy, role, name):
        raise PermissionError(f"{role}: read denied")
    return connection.execute(f"SELECT count(*) FROM {name}").fetchone()[0]


def attempt_switch(connection, root, label, expected, mapping, policy, role):
    from database import replace
    directory = root / "exports" / label
    controlled = read(root / "controlled" / (label + ".json"))
    sha = digest(directory / "train.jsonl")
    if (controlled["release"] != label or controlled["train_sha256"] != sha
            or controlled["version"] != "train-" + sha or controlled["rows"] != mapping):
        raise ValueError("historical export or group mapping mismatch")
    actual = {n: read(directory / (n + (".jsonl" if n == "train" else ".json"))) for n in NAMES}
    if actual != expected:
        raise ValueError("historical payload mismatch")
    reasons = inspect(actual, controlled["rows"], policy, role)
    if not reasons:
        replace(connection, label, actual)
    return reasons
