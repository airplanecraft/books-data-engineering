"""Prove that exhausted attempts leave the last successful task resumable.
Book: Chapter 18, section 18.3
Run: python solutions/ch18/resume.py
"""
from pathlib import Path
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch18"))
from engine import run, step
from files import HERE, read

with tempfile.TemporaryDirectory() as scratch:
    work = Path(scratch)
    up, out = HERE / "start/upstream", work / "out"
    try:
        run(up, work, out, failures=2)
    except TimeoutError:
        print("last durable task:", read(work / "checkpoint.json")["last"])
    assert not out.exists()
    for task in ("validate", "package"):
        print("resumed:", step(task, up, work, out))
