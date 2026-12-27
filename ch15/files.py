"""Verify the fixed inventory for each evidence package.
Book: Chapter 15, section 15.1
Run: python ch15/check.py
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACT = {"facts.json", "lineage.json"}
SEARCH = {"corpus.json", "queries.json", "results.json", "metrics.json", "lineage.json"}
SUP = {"tickets.json", "dialogue.json", "outcomes.json", "access.json"}
OUT = {"events.json", "features.json", "review.json", "groups.json", "cards.json", "lineage.json"}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def manifest(folder, names, version, source):
    rows, files = {}, {}
    for name in sorted(names):
        path = folder / name
        value = read(path)
        rows[name] = len(value) if isinstance(value, list) else 1
        files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(batch="desk-104", version=version, source=source, rows=rows, files=files)


def verify(folder, names, version, source):
    paths = list(folder.iterdir())
    if {p.name for p in paths} != names | {"manifest.json"}:
        raise ValueError("unexpected file inventory")
    if any(p.is_symlink() or not p.is_file() for p in paths):
        raise ValueError("unexpected file type")
    if manifest(folder, names, version, source) != read(folder / "manifest.json"):
        raise ValueError("manifest mismatch")
