"""Persist each successful task and resume from its last durable boundary.
Book: Chapter 18, section 18.3
Run: python ch18/run.py
"""
from pathlib import Path
from files import read, write
from tasks import TASKS, capture, package, validate


def step(name, up, work, out, fail=False):
    work.mkdir(parents=True, exist_ok=True)
    marker = work / "checkpoint.json"
    current = read(marker) if marker.exists() else {"last": None}
    state = capture(up)
    previous = current["last"]
    if previous and current["state"] != state:
        raise ValueError("input changed since last commit")
    rank = TASKS.index(name)
    if previous and TASKS.index(previous) >= rank:
        return previous
    if rank and previous != TASKS[rank - 1]:
        raise ValueError("missing predecessor for " + name)
    if fail:
        raise TimeoutError("temporary read timeout")
    if name == "validate":
        validate(state)
    if name == "package":
        package(state, out)
    staging = marker.with_suffix(".pending")
    write(staging, dict(last=name, state=state))
    staging.replace(marker)
    return name


# region: retry
def run(up, work, out, failures=0):
    for task in TASKS:
        for attempt in (1, 2):
            try:
                fail = task == "validate" and attempt <= failures
                last = step(task, up, work, out, fail)
            except TimeoutError:
                print(f"{task} attempt={attempt} timeout; checkpoint=capture")
                if attempt == 2:
                    raise
            else:
                print(f"{task} attempt={attempt} checkpoint={last}")
                break
# endregion
