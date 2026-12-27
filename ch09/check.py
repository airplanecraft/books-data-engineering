"""Compare the published state with a full rebuild of the notification history.
Book: Chapter 9, section 9.4
Run: python ch09/check.py
"""
import argparse
from pathlib import Path
from files import HERE, read, upstream_names, verify
from merge import apply, full
from run import EXTRA


def check(folder):
    verify(folder, upstream_names() | EXTRA, "ch09-v1", "ch08")
    events = read(folder / "notifications.json")
    apply(events, {}, {}, {})
    if read(folder / "current.json") != full(events):
        raise ValueError("rebuild differs")
    print("verified current state, notification history and upstream files")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=HERE / "out")
    check(p.parse_args().out)
