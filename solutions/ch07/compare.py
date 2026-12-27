"""Compare all accepted business records before and after repair.
Book: Chapter 7, section 7.6
Run: python solutions/ch07/compare.py ch07/out ch07/work/fixed
"""
import argparse
import json
from pathlib import Path


def accepted(folder):
    rows = json.loads((folder / "accepted.json").read_text())
    return {(r["type"], r["id"]): r for r in rows}


def compare(before, after):
    old, new = accepted(before), accepted(after)
    changed = [key for key in old if old[key] != new.get(key)]
    added = sorted(new.keys() - old.keys())
    print(f"unchanged={len(old) - len(changed)} changed={len(changed)} added={added}")
    print("before", len(old), "after", len(new), "removed", sorted(old.keys() - new.keys()))
    print("policy", new[("application", "APP-209")]["policy_id"])
    assert new[("application", "APP-209")]["policy_id"] == "P-H201"
    if changed or added != [("application", "APP-209")]:
        raise ValueError("unexpected repair difference")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    args = p.parse_args()
    compare(args.before, args.after)
