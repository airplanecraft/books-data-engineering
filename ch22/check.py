"""Verify the migration package against an independent fixture replay.
Book: Chapter 22, section 22.3
Run: python ch22/check.py
"""
import argparse
from pathlib import Path
from replay import simulate
from storage import HERE, OUTPUT, read, verify

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    folder = parser.parse_args().out
    verify(folder, OUTPUT, "ch22-v1", "ch14+19")
    actual = tuple(read(folder/name) for name in OUTPUT)
    if actual != simulate(HERE/"start/ch14", HERE/"start/ch19", HERE/"start/supplement"):
        raise ValueError("fixture replay differs")
    print("verified 3 generations, 5 decisions, 1 refused fallback")
