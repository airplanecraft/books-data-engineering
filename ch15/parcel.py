"""Reconstruct the tracking screen visible to a parcel desk.
Book: Chapter 15, section 15.6
Run: python ch15/parcel.py
"""
import argparse
from pathlib import Path

from files import HERE, read


def status(record, cutoff):
    visible = [r for r in record["observations"] if r["effective"] <= record["asked_at"]
               and r["received"] <= cutoff]
    return max(visible, key=lambda r:r["effective"])["state"] if visible else "unknown"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path, default=HERE/"parcel.json")
    data = read(parser.parse_args().file)
    for cutoff in (data["asked_at"],data["review_at"]):
        print(cutoff,status(data,cutoff))
