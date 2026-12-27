"""Check the window package against its journal and fixed inputs.
Book: Chapter 21, section 21.3
Run: python ch21/check.py
"""
import argparse
from pathlib import Path
from files import HERE, OUT, SUP, UP, read, verify
from replay import replay


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--from", dest="up", type=Path, default=HERE / "start/upstream")
    args = parser.parse_args()
    sup = HERE / "start/supplement"
    verify(args.up, UP, "ch18-v1", "ch10")
    verify(sup, SUP, "ch21-fixture-v1", "ch21")
    verify(args.out, OUT, "ch21-v1", "ch18")
    expected = replay(read(args.up / "changes.json") + read(sup / "continuation.json"))
    actual = read(args.out / "windows.json"), read(args.out / "journal.json")
    if actual != expected:
        raise ValueError("window replay mismatch")
    print(f"verified {len(actual[0])} windows and {len(actual[1])} journal entries")
