"""Rebuild after the other eligible group withdraws.
Book: Chapter 17, section 17.4
Run: python solutions/ch17/withdrawal.py
"""
import tempfile
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch17"))
from files import HERE
from run import build
from withdraw import issue

with tempfile.TemporaryDirectory() as temporary:
    policy = Path(temporary)
    issue("F505.1", policy)
    before, old = build(HERE / "start/ch16", HERE / "start/supplement")
    after, new = build(HERE / "start/ch16", policy)
    remaining = [row["turn_id"] for row in new["lineage.json"]["rows"]]
    assert remaining == ["F503.1"] and after.splitlines() == before.splitlines()[:1]
    assert old["lineage.json"]["version"] != new["lineage.json"]["version"]
    print("remaining:", remaining[0], "file version changed")
