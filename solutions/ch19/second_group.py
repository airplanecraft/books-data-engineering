"""Withdraw the second group as well and test the historical exports.
Book: Chapter 19, section 19.6
Run: python solutions/ch19/second_group.py
"""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch19"))
from intake import NAMES, REQUIRED, read
from policy import attempt_switch, export, revise
from run import HOME, rehearsal
from database import replace
import duckdb


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        out, work = Path(folder) / "out", Path(folder) / "work"
        rehearsal([HOME / "start" / f"ch{n}" for n in REQUIRED], out, work)
        policy = read(out / "permissions.json")
        links = read(out / "controlled/r2.json")["rows"]
        rows = {n:read(out/"exports/r2"/(n+(".jsonl" if n=="train" else ".json"))) for n in NAMES}
        revised, kept, updated = revise(rows, links, policy,
                                        {"clock":"2026-11-05T10:17:00Z","group_key":links[0]["group_key"]})
        updated["version"] = "access-v3"
        with duckdb.connect(str(work / "release.duckdb")) as db:
            replace(db, "r3", revised)
            export(out, "r3", revised, kept)
            reasons = attempt_switch(db, out, "r2", rows, links, updated, "new-store")
            print("eligible training rows", len(kept))
            print("switch to r2", reasons)
            print("active", db.execute("SELECT release FROM active").fetchone()[0])
