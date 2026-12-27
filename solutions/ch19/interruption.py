"""Stop after the third replacement and inspect both connections.
Book: Chapter 19, section 19.6
Run: python solutions/ch19/interruption.py
"""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch19"))
from intake import REQUIRED
from run import HOME, rehearsal


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        log = rehearsal([HOME / "start" / f"ch{n}" for n in REQUIRED], root/"out", root/"work", 3)
        for key in ("failure", "after_rollback", "fresh_reader"):
            print(key, log[key])
