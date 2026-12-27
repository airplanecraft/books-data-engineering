"""Read fixed input receipts and write stable JSON.
Book: Chapter 20, section 20.1
Run: python ch20/run.py
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPORTS = ["facts.json", "corpus.json", "eval.json", "train.jsonl"]
REQUIRED = {"run.json", "initial.sql", "baseline.json", "changes.json",
            "release-log.json", "permissions.json"}
for version in ("r1", "r2"):
    REQUIRED.add(f"controlled/{version}.json")
    REQUIRED.update(f"exports/{version}/{name}" for name in EXPORTS)


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root, names, version):
    receipt = read(root / "manifest.json")
    if (receipt["batch"], receipt["version"]) != ("desk-104", version):
        raise ValueError("wrong batch or version")
    if set(receipt["files"]) != names or set(receipt["rows"]) != names:
        raise ValueError("incomplete receipt")
    for name in names:
        path = root / name
        if not path.resolve().is_relative_to(root.resolve()) or sha(path) != receipt["files"][name]:
            raise ValueError(f"invalid file: {name}")
        if path.suffix == ".jsonl":
            value = [json.loads(line) for line in path.read_bytes().splitlines()]
        else:
            value = read(path) if path.suffix == ".json" else None
        count = len(value) if isinstance(value, list) else 1
        if count != receipt["rows"][name]:
            raise ValueError(f"wrong row count: {name}")


def scenario():
    root = HERE / "start/supplement"
    if read(root / "manifest.json")["files"] != {"scenario.json": sha(root / "scenario.json")}:
        raise ValueError("changed scenario")
    return read(root / "scenario.json")
