"""Check the Thursday repair and an independent source-version mismatch.
Book: Chapter 18, section 18.4
Run: python solutions/ch18/week.py
"""
from pathlib import Path
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch18"))
from backfill import compare, digest, repair, seed

with tempfile.TemporaryDirectory() as scratch:
    week = Path(scratch) / "week"
    seed(week)
    day = "2026-11-05"
    compare(week, day)
    source = week / "sources" / (day + ".json")
    target = week / "daily" / source.name
    saved = digest(target)
    source.write_bytes(source.read_bytes() + b" ")
    try:
        repair(week, day)
    except ValueError as error:
        print(error)
    assert digest(target) == saved
