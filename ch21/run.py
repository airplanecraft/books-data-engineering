"""Read the issued chapter package and replay its continuation.
Book: Chapter 21, section 21.3
Run: python ch21/run.py
"""
import argparse
from pathlib import Path
from files import HERE, UP, SUP, OUT, verify, read, write, manifest
from replay import replay


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="up", type=Path, default=HERE / "start/upstream")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    supplement = HERE / "start/supplement"
    verify(args.up, UP, "ch18-v1", "ch10")
    verify(supplement, SUP, "ch21-fixture-v1", "ch21")
    events = read(args.up / "changes.json") + read(supplement / "continuation.json")
    windows, journal = replay(events)
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out / "windows.json", windows)
    write(args.out / "journal.json", journal)
    write(args.out / "manifest.json", manifest(args.out, OUT, "ch21-v1", "ch18"))
    for entry in journal:
        print(f"offset={entry['position']} window={entry['start'][11:16]} "
              f"{entry['action']} {entry['before']} -> {entry['after']}")


if __name__ == "__main__":
    main()
