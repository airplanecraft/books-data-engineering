"""Check the published interval, source identity, and change positions.
Book: Chapter 18, section 18.4
Run: python ch18/check.py
"""
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from files import HERE, OUT, UP, read, verify
from tasks import TASKS, validate


def check(out):
    verify(out, OUT, "ch18-v1", "ch10")
    state = validate(read(out / "run.json"))
    changes = read(out / "changes.json")
    start, stop = map(datetime.fromisoformat, state["interval"])
    if (state["batch"] != "desk-104" or state["checkpoint"] != "package"
            or state["tasks"] != TASKS or state["input_version"] != "ch10-v1"
            or set(state["input_sha256"]) != UP or stop - start != timedelta(days=1)
            or state["interval"][0] != state["day"] + "T00:00:00Z"):
        raise ValueError("invalid completed run")
    expected = [dict(position=i, **row, event_at=state["clock"], arrived_at=state["clock"])
                for i, row in enumerate(state["baseline"], 1)]
    if changes != expected:
        raise ValueError("change journal differs from captured baseline")
    print(f"verified {state['batch']} day={state['day']} positions={len(changes)}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=HERE / "out")
    check(p.parse_args().out)
