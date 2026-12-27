"""Issue a separate desk delivery for a quality exercise.
Book: Chapter 7, section 7.4
Run: python ch07/practice.py repair --dest ch07/work/repair
"""
import argparse
import shutil
from pathlib import Path

from bundles import HERE, count, digest, read, write


def prepare(case, dest):
    shutil.copytree(HERE / "start/supplement", dest)
    records = read(dest / "records.json")
    control = read(dest / "control.json")
    if case == "repair":
        row = next(r for r in records if r["id"] == "APP-209")
        row["policy_id"] = "P-H201"
    elif case == "currency":
        control["currency"] = "EUR"
    elif case == "stale":
        control["as_of"] = "2026-11-05T10:08:00Z"
    write(dest / "records.json", records)
    write(dest / "control.json", control)
    m = read(dest / "manifest.json")
    for name in m["files"]:
        m["files"][name] = digest(dest / name)
        m["rows"][name] = count(dest / name)
    write(dest / "manifest.json", m)
    print(f"issued {case} delivery")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=["repair", "currency", "stale"])
    parser.add_argument("--dest", type=Path, required=True)
    args = parser.parse_args()
    prepare(args.case, args.dest)
