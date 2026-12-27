"""Check the declared inventory against the observed files.
Book: Chapter 7, section 7.2
Run: python ch07/check.py
"""
import csv
import hashlib
import json
from pathlib import Path

import duckdb


HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def count(path):
    if path.suffix == ".parquet":
        return duckdb.read_parquet(str(path)).count("*").fetchall()[0][0]
    if path.suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as stream:
            return sum(1 for _ in csv.DictReader(stream))
    obj = read(path)
    return len(obj) if isinstance(obj, list) else 1


def inventory(folder):
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*")
            if p.is_file() and p != folder / "manifest.json"}


def verify(folder, expected, batch):
    m = read(folder / "manifest.json")
    if m["batch"] != batch:
        raise ValueError(f"{folder.name}: unexpected batch")
    for name in sorted(expected - inventory(folder)):
        raise ValueError(f"{folder.name}: missing {name}")
    if set(m["files"]) != expected or inventory(folder) != expected:
        raise ValueError(f"{folder.name}: inventory differs")
    for name in sorted(expected):
        path = folder / name
        if not path.resolve().is_relative_to(folder.resolve()) or digest(path) != m["files"][name]:
            raise ValueError(f"{name}: path or digest differs")
        observed = count(path)
        if "rows" in m:
            declared = m["rows"][name]
        else:
            declared = m["entries"][name]["rows"]
            if declared is None and path.name == "manifest.json":
                declared = 1
        if declared != observed:
            raise ValueError(f"{name}: expected {declared} rows, found {observed}")


def inputs(five, six, extra):
    for folder, label in [(five, "ch05"), (six, "ch06")]:
        contract = read(HERE / (label + "-contract.json"))
        verify(folder, set(contract["files"]), contract["batch"])
    verify(extra, {"control.json", "records.json"}, "desk-104")
    if digest(five / "upstream/source/manifest.json") != digest(six / "source/manifest.json"):
        raise ValueError("source batches disagree")
