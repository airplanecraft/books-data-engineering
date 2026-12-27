"""Validate named chapter packages before reading teaching inputs.
Book: Chapter 22, section 22.2
Run: python ch22/run.py
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
UP14 = "corpus.json lineage.json metrics.json queries.json results.json".split()
UP19 = "baseline.json changes.json initial.sql permissions.json release-log.json run.json".split()
for release in ("r1", "r2"):
    UP19.append(f"controlled/{release}.json")
    UP19.extend(f"exports/{release}/{name}" for name in ("facts.json", "corpus.json", "eval.json", "train.jsonl"))
OUTPUT = ["indexes.json", "migration.json"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def manifest(folder, names, version, source):
    rows, files = {}, {}
    for name in names:
        path = folder/name
        if not path.resolve().is_relative_to(folder.resolve()):
            raise ValueError("path escapes package")
        data = path.read_bytes()
        files[name] = hashlib.sha256(data).hexdigest()
        if name.endswith(".json"):
            value = json.loads(data)
            rows[name] = len(value) if isinstance(value, list) else 1
        else:
            rows[name] = len(data.splitlines()) if name.endswith(".jsonl") else 1
    return dict(batch="desk-104", version=version, source=source, files=files, rows=rows)


def verify(folder, names, version, source):
    if read(folder/"manifest.json") != manifest(folder, names, version, source):
        raise ValueError(f"invalid {version} package")
