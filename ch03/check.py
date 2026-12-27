"""Check all expected handoff files against their recorded digests.
Book: Chapter 3, section 3.4
Run: python ch03/check.py
"""
import argparse
import json
from pathlib import Path
from run import HERE, NAMES, digest


def check(folder: Path) -> None:
    hashes = json.loads((folder / "manifest.json").read_bytes())["files"]
    expected = {"orders.csv", "receipts.csv", "customer_map.csv", "roles.csv",
                "source/manifest.json", *("source/" + name for name in NAMES)}
    if set(hashes) != expected:
        raise ValueError("unexpected manifest entries")
    for name in sorted(expected):
        if digest((folder / name).read_bytes()) != hashes[name]:
            raise ValueError(f"output digest mismatch: {name}")
    print(f"verified files={len(expected)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    try:
        check(parser.parse_args().out)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"STOP: {error}\n")
