"""Look up coverage at one effective time or audit a version file.
Book: Chapter 8, section 8.3
Run: python ch08/lookup.py
"""
import argparse
from pathlib import Path

from files import HERE, read
from history import active, audit

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path, default=HERE / "out/history.json")
    parser.add_argument("--policy", default="P-H201")
    parser.add_argument("--when", default="2026-11-01T00:00:00Z")
    args = parser.parse_args()
    rows = read(args.file)
    problems = audit(rows)
    if problems:
        raise SystemExit("\n".join(problems))
    matches = active(rows, args.policy, args.when)
    if not matches:
        print("no recorded term")
    for row in matches:
        print(row["version_key"], row["coverage_cents"], row["source_id"], sep=" | ")
