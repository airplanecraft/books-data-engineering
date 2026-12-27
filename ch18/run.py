"""Build the run package using a bounded retry and a fixed input interval.
Book: Chapter 18, section 18.3
Run: python ch18/run.py
"""
import argparse
import tempfile
from pathlib import Path
from engine import run
from files import HERE


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="up", type=Path, default=HERE / "start/upstream")
    p.add_argument("--out", type=Path, default=HERE / "out")
    p.add_argument("--failures", type=int, choices=(0, 1, 2), default=0)
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as work:
        run(args.up, Path(work), args.out, args.failures)
