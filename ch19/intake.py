"""Verify the five issued packages.
Book: Chapter 19, section 19.1
Run: python ch19/run.py
"""
import hashlib
import json
from pathlib import Path

REQUIRED = {
    12: "facts lineage", 14: "corpus lineage metrics queries results",
    16: "eval lineage candidates checks comparison coverage holdout",
    17: "exclusions lineage permissions train", 18: "changes run",
}
NAMES = ("facts", "corpus", "eval", "train")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text().splitlines()]
    return json.loads(path.read_text())


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8", newline="\n") as stream:
        if path.suffix == ".jsonl":
            for row in value:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        else:
            stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def verify(directory, number):
    expected = {k + (".jsonl" if k == "train" else ".json") for k in REQUIRED[number].split()}
    receipt = read(directory / "manifest.json")
    if receipt["batch"] != "desk-104" or receipt["version"] != f"ch{number}-v1":
        raise ValueError(f"rerun ch{number}: batch or rule mismatch")
    if set(receipt["files"]) != expected or set(receipt["rows"]) != expected:
        raise ValueError(f"rerun ch{number}: incomplete file inventory")
    data = {}
    for name in sorted(expected):
        path = directory / name
        if path.is_symlink() or digest(path) != receipt["files"][name]:
            raise ValueError(f"rerun ch{number}: digest {name}")
        rows = read(path)
        if receipt["rows"][name] != (len(rows) if isinstance(rows, list) else 1):
            raise ValueError(f"rerun ch{number}: count {name}")
        data[path.stem] = rows
    return receipt, data


def training(train, quality, parents, clock):
    mapping = train["lineage"]
    sha = parents[17]["files"]["train.jsonl"]
    if (mapping["train_sha256"] != sha or mapping["version"] != "train-" + sha
            or mapping["parents"] != parents[16]["files"]
            or {mapping["as_of"], train["permissions"]["as_of"], quality["lineage"]["as_of"]} != {clock}):
        raise ValueError("rerun ch17: training lineage or permission clock")
    candidates = {r["turn_id"]: r for r in quality["candidates"]}
    held = {r["group_key"] for r in quality["holdout"]}
    seen = set()
    for i, (row, link) in enumerate(zip(train["train"], mapping["rows"], strict=True), 1):
        key = link["turn_id"]
        item = candidates[key]
        group = item["group_key"]
        permission = train["permissions"]["groups"][group]
        if (group in held or link["line"] != i or link["group_key"] != group or key in seen
                or row != {k: item[k] for k in ("prompt", "completion")}
                or permission["purpose"] != "supervised-training" or permission["granted_at"] > clock
                or (permission["revoked_at"] and permission["revoked_at"] <= clock)):
            raise ValueError(f"rerun ch17: line {i} group, content or permission")
        seen.add(key)


def intake(paths):
    receipts, inputs = {}, {}
    for number, path in zip(REQUIRED, paths, strict=True):
        receipts[number], inputs[number] = verify(path, number)
    clock = inputs[18]["run"]["clock"]
    if inputs[18]["run"]["batch"] != "desk-104" or inputs[18]["run"]["checkpoint"] != "package":
        raise ValueError("rerun ch18: incomplete batch")
    grants = inputs[18]["run"]["permissions"]
    if not any(g["purpose"] == "daily-run" and g["role"] == "scheduler"
               and g["starts"] <= clock < g["expires"] and (not g["withdrawn"] or g["withdrawn"] > clock)
               for g in grants):
        raise ValueError("rerun ch18: scheduler permission")
    if (inputs[12]["lineage"]["role"] != "claims-desk" or inputs[12]["lineage"]["customer_export"]
            or inputs[16]["lineage"]["role"] != "quality-desk" or inputs[16]["lineage"]["customer_export"]
            or inputs[14]["lineage"]["as_of"] > clock):
        raise ValueError("incompatible desk policy or corpus clock")
    training(inputs[17], inputs[16], receipts, clock)
    return receipts, inputs
