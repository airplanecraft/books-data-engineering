"""Inspect the effect of delivering a file of revisions one row at a time.
Book: Chapter 9, section 9.3
Run: python ch09/practice.py ch09/start/supplement/events.json
"""
import argparse
from pathlib import Path
from files import read
from merge import apply


def inspect(path: Path) -> None:
    events = read(path)
    seen, versions, state = {}, {}, {}
    for index, row in enumerate(events, 1):
        try:
            apply([row], seen, versions, state)
        except ValueError as error:
            raise SystemExit(f"STOP before delivery {index}: {error}") from error
        current = state[row["case_id"], row["leg"]]
        print(f'{index} {row["event_id"]} -> rev {current["rev"]} {current["status"]}')


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path)
    inspect(parser.parse_args().events)
