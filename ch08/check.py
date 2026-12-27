"""Check the delivery, the copied input and the derived tables.
Book: Chapter 8, section 8.4
Run: python ch08/check.py
"""
import argparse
from pathlib import Path

from files import HERE, descriptor, read, upstream_names, verify
from history import audit, derive


def check(folder):
    source = upstream_names()
    derived = {"policies.json", "facts.json", "history.json"}
    verify(folder, source | derived | {"source-manifest.json"}, "ch08-v1", "ch07")
    original = descriptor(folder, source, "ch07-v1", ["ch05", "ch06", "supplement"])
    if original != read(folder / "source-manifest.json"):
        raise ValueError("copied source differs")
    for name, expected in derive(read(folder / "accepted.json")).items():
        if read(folder / name) != expected:
            raise ValueError(f"{name} disagrees with accepted records")
    issues = audit(read(folder / "history.json"))
    if issues:
        raise ValueError(issues)
    print("history verified | gaps=0 | overlaps=0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    check(parser.parse_args().out)
