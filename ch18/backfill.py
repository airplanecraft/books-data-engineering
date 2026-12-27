"""Repair one issued partition and compare all seven before and after.
Book: Chapter 18, section 18.4
Run: python ch18/backfill.py
"""
import argparse
import hashlib
import shutil
from datetime import date, timedelta
from pathlib import Path
from files import HERE, read, write


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repair(week, day):
    sources, daily = week / "sources", week / "daily"
    inventory = read(week / "issued.json")
    if day not in inventory:
        raise ValueError("day outside issued week")
    source = sources / (day + ".json")
    if digest(source) != inventory[day]:
        raise ValueError("input version differs from issued version")
    data = read(source)
    if data["day"] != day:
        raise ValueError("misfiled day")
    target = daily / (day + ".json")
    pending = target.with_suffix(".pending")
    write(pending, dict(day=day, total=sum(data["counts"]), version=inventory[day]))
    pending.replace(target)


def seed(dest):
    if dest.exists():
        raise ValueError("choose a fresh directory")
    sources, daily = dest / "sources", dest / "daily"
    sources.mkdir(parents=True)
    daily.mkdir()
    inventory = {}
    for offset in range(7):
        day = (date(2026, 11, 2) + timedelta(days=offset)).isoformat()
        source = sources / (day + ".json")
        write(source, dict(day=day, counts=[offset + 1, 2]))
        inventory[day] = digest(source)
    write(dest / "issued.json", inventory)
    for day in inventory:
        repair(dest, day)
    # A corrected source has been issued; its previous daily result still exists.
    day = "2026-11-05"
    source = sources / (day + ".json")
    write(source, dict(day=day, counts=[4, 3]))
    inventory[day] = digest(source)
    write(dest / "issued.json", inventory)


def compare(dest, day):
    paths = sorted((dest / "daily").glob("*.json"))
    before = {p: digest(p) for p in paths}
    repair(dest, day)
    for p in paths:
        change = "changed" if before[p] != digest(p) else "unchanged"
        print(p.stem, change, "total=" + str(read(p)["total"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--week", type=Path, default=HERE / "work/week")
    p.add_argument("--day", default="2026-11-05")
    args = p.parse_args()
    if not args.week.exists():
        seed(args.week)
    compare(args.week, args.day)
