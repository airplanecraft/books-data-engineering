"""Issue a teaching withdrawal in a separate policy directory.
Book: Chapter 17, section 17.4
Run: python ch17/withdraw.py F503.1 --to ch17/work/withdrawn
"""
import argparse
from pathlib import Path
from files import HERE, SUP, inventory, read, verify, write


def issue(turn, target):
    origin = HERE / "start/supplement"
    verify(origin, SUP, "ch17-policy-v1", "training-desk")
    rows = read(HERE / "start/ch16/candidates.json")
    key = next(r["group_key"] for r in rows if r["turn_id"] == turn)
    when = "2026-11-05T10:16:00Z"
    if target.resolve() == origin.resolve() or (target.exists() and any(target.iterdir())):
        raise ValueError("choose an empty policy directory")
    target.mkdir(parents=True, exist_ok=True)
    write(target / "decisions.json", read(origin / "decisions.json"))
    write(target / "withdrawals.json", dict(as_of=when, groups={key: when}))
    write(target / "manifest.json", inventory(target, SUP, "ch17-policy-v1", "training-desk"))
    print("withdrawn:", turn, "at", when)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("turn")
    parser.add_argument("--to", type=Path, required=True)
    args = parser.parse_args()
    issue(args.turn, args.to)
