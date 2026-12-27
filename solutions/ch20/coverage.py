"""Check a quiet shift when its delivery agreement changes.
Book: Chapter 20, section 20.4
Run: python solutions/ch20/coverage.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch20"))
from run import assess
from files import scenario

spec = scenario()
quiet = dict(spec["runs"][1], covered="2026-11-05T10:15:00Z")
for expected in (False, True):
    result = assess(dict(quiet, expected=expected), spec["clock"], spec["age_limit_s"])
    print(expected, result["age_s"], result["signals"])
