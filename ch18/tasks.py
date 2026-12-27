"""Apply the three fixed tasks to an issued day.
Book: Chapter 18, section 18.1
Run: python ch18/manual.py capture
"""
from datetime import date, timedelta
from files import OUT, UP, manifest, read, verify, write

TASKS = ["capture", "validate", "package"]


def capture(up):
    verify(up, UP, "ch10-v1", "ch09")
    op = read(up / "operations.json")
    clock = read(up / "lineage.json")["clock"]
    day = date.fromisoformat(op["day"])
    start = day.isoformat() + "T00:00:00Z"
    stop = (day + timedelta(days=1)).isoformat() + "T00:00:00Z"
    if op["tasks"] != TASKS or op["batch"] != "desk-104":
        raise ValueError("unexpected task plan or batch")
    return dict(**op, clock=clock, input_version="ch10-v1",
                input_sha256=read(up / "manifest.json")["files"],
                interval=[start, stop])


def validate(state):
    clock = state["clock"]
    permitted = any(g["role"] == "scheduler" and g["purpose"] == "daily-run"
                    and g["order_id"] is None and g["subject"] is None
                    and g["starts"] <= clock < g["expires"]
                    and (g["withdrawn"] is None or clock < g["withdrawn"])
                    for g in state["permissions"])
    if not permitted:
        raise ValueError("daily-run permission unavailable at supplied clock")
    keys = set()
    for row in state["baseline"]:
        if row["key"] in keys or type(row["rows"]) is not int or row["rows"] < 0:
            raise ValueError("invalid baseline")
        keys.add(row["key"])
    return state


def package(state, dest):
    dest.mkdir(parents=True, exist_ok=True)
    changes = [dict(position=i, **row, event_at=state["clock"], arrived_at=state["clock"])
               for i, row in enumerate(state["baseline"], 1)]
    write(dest / "changes.json", changes)
    write(dest / "run.json", dict(**state, checkpoint="package"))
    write(dest / "manifest.json", manifest(dest, OUT, "ch18-v1", "ch10"))
