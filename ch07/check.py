"""Rebuild the routing decision using the retained source deliveries.
Book: Chapter 7, section 7.4
Run: python ch07/check.py
"""
import argparse
from pathlib import Path

from bundles import HERE, inputs, inventory, read, verify
from quality import assess


def check(out):
    five, six, extra = (out / "raw" / n for n in ("ch05", "ch06", "supplement"))
    inputs(five, six, extra)
    names = {"accepted.json", "rejected.json"}
    for sub in (five, six, extra):
        prefix = sub.relative_to(out).as_posix()
        names.update(prefix + "/" + n for n in inventory(sub) | {"manifest.json"})
    verify(out, names, "desk-104")
    m = read(out / "manifest.json")
    if (m["version"], m["source"]) != ("ch07-v1", ["ch05", "ch06", "supplement"]):
        raise ValueError("wrong rules or source labels")
    passed, failed = assess(five, six, extra)
    if (passed, failed) != (read(out/"accepted.json"), read(out/"rejected.json")):
        raise ValueError("routing differs from source evidence")
    print(f"verified desk-104: {len(passed)} accepted, {len(failed)} rejected")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=HERE/"out")
    try:
        check(p.parse_args().out)
    except (ValueError, KeyError, OSError) as exc:
        p.exit(1, f"STOP: {exc}\n")
