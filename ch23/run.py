"""Exercise the release and recovery stages.
Book: Chapter 23, section 23.3
Run: python ch23/run.py
"""
import argparse
import json
import shutil
from pathlib import Path

import duckdb

from tables import HERE, archive, build, inspect_batch, install, read, save, snapshot


def intake(root, out):
    batch = read(root / "inputs/initial/batch.json")
    missing = inspect_batch(batch, batch["pages"])
    if not missing:
        raise ValueError("expected incomplete initial delivery")
    out.mkdir(parents=True, exist_ok=True)
    save(out / "intake.json", dict(batch=batch["batch"], rejected=missing))
    print("intake rejected missing=" + ",".join(missing))
    return batch


def prepare(root, out):
    batch = read(root / "inputs/initial/batch.json")
    receipt = read(out / "intake.json")
    missing = inspect_batch(batch, batch["pages"])
    if receipt != dict(batch=batch["batch"], rejected=missing):
        raise ValueError("intake decision does not match source")
    events = read(root / "events/timeline.json")
    grant, withdrawal, notice, label, fault = events
    if missing != [notice["page"]]:
        raise ValueError("repair notice does not cover missing pages")
    pages = batch["pages"] + [read(root / "inputs/repair" / (notice["page"] + ".json"))]
    if inspect_batch(batch, pages):
        raise ValueError("supplement does not supply required page")
    grants = set(grant["training"]) - set(withdrawal["training"])
    outputs, groups = build(batch, pages, grants, label)
    archive(out / "candidate", "v2", outputs, groups)
    differences = {}
    for table, rows in outputs.items():
        old_path = root / "old/archive" / (table + ".jsonl")
        old_rows = [json.loads(line) for line in old_path.read_text().splitlines()]
        differences[table] = dict(added=[r for r in rows if r not in old_rows],
                                  removed=[r for r in old_rows if r not in rows])
    save(out / "differences.json", differences)
    print("candidate " + " ".join(f"{key}={len(rows)}" for key, rows in outputs.items()))
    return grants, fault


def release(root, out, grants, fault):
    candidate = out / "candidate"
    dbfile = out / "release.duckdb"
    shutil.copyfile(root / "old/release.duckdb", dbfile)
    with duckdb.connect(str(dbfile)) as db:
        initial = snapshot(db)
        try:
            install(db, candidate, "v2", grants, fault["after_table"])
        except InterruptedError as error:
            if snapshot(db) != initial:
                raise ValueError("partial release visible")
            print(f"interrupted after {error}; all four tables still v1")
        with duckdb.connect(str(dbfile)) as reader:
            reader.execute("BEGIN")
            first = reader.execute("SELECT version FROM facts LIMIT 1").fetchone()[0]
            install(db, candidate, "v2", grants)
            if snapshot(reader) != initial:
                raise ValueError("reader crossed versions")
            reader.execute("COMMIT")
            if first != "v1" or snapshot(reader) != snapshot(db):
                raise ValueError("reader refresh failed")
            print("retry committed; held reader=v1; refreshed reader=v2")
    with duckdb.connect(str(dbfile)) as db:
        current = snapshot(db)
        try:
            install(db, root / "old/archive", "v1", grants)
        except ValueError as error:
            if str(error) != "withdrawn group GA" or snapshot(db) != current:
                raise
            print(f"rollback refused: {error}; active=v2")
        else:
            raise ValueError("withdrawn archive accepted")
        save(out / "accepted.json", {k: [json.loads(line) for _, line in rows]
                                     for k, rows in current.items()})


def main(root, out, stage):
    if stage in ("all", "intake"):
        intake(root, out)
    if stage in ("all", "build", "release"):
        grants, fault = prepare(root, out)
        if stage != "build":
            release(root, out, grants, fault)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("all", "intake", "build", "release"), default="all")
    parser.add_argument("--out", type=Path, default=HERE / "work")
    args = parser.parse_args()
    try:
        main(HERE, args.out, args.stage)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"STOP: {error}\n")
