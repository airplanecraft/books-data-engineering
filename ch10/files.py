"""Verify the fixed file contract and fingerprint each delivery.
Book: Chapter 10, section 10.1
Run: python ch10/check.py
"""
import csv
import hashlib
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def count(path):
    if path.suffix == ".csv":
        with path.open(encoding="utf8", newline="") as stream:
            return sum(1 for _ in csv.DictReader(stream))
    if path.suffix == ".parquet":
        return duckdb.read_parquet(str(path)).count("*").fetchall()[0][0]
    data = read(path)
    return len(data) if isinstance(data, list) else 1


def descriptor(folder, names, version, source):
    files, rows = {}, {}
    for name in sorted(names):
        path = folder / name
        files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        rows[name] = count(path)
    return dict(batch="desk-104", version=version, source=source, rows=rows, files=files)


def verify(folder, names, version, source):
    paths = list(folder.rglob("*"))
    if any(p.is_symlink() for p in paths):
        raise ValueError("symbolic link in delivery")
    found = {p.relative_to(folder).as_posix() for p in paths if p.is_file()}
    if found != set(names) | {"manifest.json"}:
        raise ValueError("delivery inventory differs")
    if read(folder / "manifest.json") != descriptor(folder, names, version, source):
        raise ValueError("delivery manifest differs")


def upstream_names():
    return set(read(HERE / "input-files.json"))
