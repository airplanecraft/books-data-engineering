"""Read and verify a closed inventory of local files.
Book: Chapter 17, section 17.1
Run: python ch17/check.py
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = set("eval holdout comparison candidates checks coverage lineage".split())
PARENT = {name + ".json" for name in PARENT}
SUP = {"decisions.json", "withdrawals.json"}
OUT = {"train.jsonl", "permissions.json", "lineage.json", "exclusions.json"}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, data):
    path.write_bytes((json.dumps(data, indent=2) + "\n").encode())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(folder, names, version, source):
    files, rows = {}, {}
    for name in sorted(names):
        path = folder / name
        files[name] = digest(path.read_bytes())
        value = (list(map(json.loads, path.read_bytes().splitlines()))
                 if path.suffix == ".jsonl" else read(path))
        rows[name] = len(value) if isinstance(value, list) else 1
    return dict(batch="desk-104", source=source, version=version, rows=rows, files=files)


def verify(folder, names, version, source):
    paths = list(folder.iterdir())
    if {p.name for p in paths} != names | {"manifest.json"}:
        raise ValueError("file inventory mismatch")
    if any(p.is_symlink() or not p.is_file() for p in paths):
        raise ValueError("unexpected file type")
    expected = inventory(folder, names, version, source)
    if expected != read(folder / "manifest.json"):
        raise ValueError("manifest mismatch")
    return expected["files"]
