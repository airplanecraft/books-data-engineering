"""Verify the reconciliation handoff, including the nested source batch.
Book: Chapter 4, section 4.4
Run: python ch04/check.py
"""
import argparse
from pathlib import Path
from run import HERE, EXPECTED, verified


def check(folder: Path) -> None:
    names = {"source/" + name for name in EXPECTED | {"manifest.json"}}
    names.add("differences.csv")
    verified(folder, names)
    verified(folder / "source", EXPECTED)
    print(f"verified files={len(names)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    try:
        check(parser.parse_args().out)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"STOP: {error}\n")
