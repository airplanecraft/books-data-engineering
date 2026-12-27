"""Inspect a chosen interruption and an optional second withdrawal.
Book: Chapter 19, section 19.6
Run: python ch19/practice.py --after 1
"""
import argparse
import duckdb
from database import replace
from intake import NAMES, REQUIRED, read
from policy import attempt_switch, export, revise
from run import HOME, rehearsal


def practice(after, turn, clock):
    folder = HOME / "work" / "practice" / (str(after) + ("-withdraw" if turn else ""))
    out, work = folder / "out", folder / "work"
    log = rehearsal([HOME / "start" / f"ch{n}" for n in REQUIRED], out, work, after)
    for key in ("failure", "after_rollback", "held_reader", "fresh_reader"):
        print(key, log[key])
    if turn is None:
        return
    policy = read(out / "permissions.json")
    links = read(out / "controlled/r2.json")["rows"]
    group = next((r["group_key"] for r in links if r["turn_id"] == turn), None)
    if not group:
        raise ValueError("turn absent from r2")
    rows = {n: read(out / "exports/r2" / (n + (".jsonl" if n == "train" else ".json")))
            for n in NAMES}
    revised, kept, updated = revise(rows, links, policy, {"clock": clock, "group_key": group})
    updated["version"] = "access-v3"
    with duckdb.connect(str(work / "release.duckdb")) as db:
        replace(db, "r3", revised)
        export(out, "r3", revised, kept)
        print("eligible training rows", len(kept))
        print("switch to r2", attempt_switch(db, out, "r2", rows, links, updated, "new-store"))
        print("active", db.execute("SELECT release FROM active").fetchone()[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--after", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--withdraw")
    parser.add_argument("--clock", choices=["2026-11-05T10:17:00Z"])
    args = parser.parse_args()
    if bool(args.withdraw) != bool(args.clock):
        parser.error("supply both --withdraw and --clock")
    practice(args.after, args.withdraw, args.clock)
