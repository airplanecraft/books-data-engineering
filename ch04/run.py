"""Reconcile each order against its settled receipts.
Book: Chapter 4, section 4.4
Run: python ch04/run.py
"""
import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

HERE = Path(__file__).resolve().parent
EXPECTED = {"orders.csv", "receipts.csv", "roles.csv", "customer_map.csv",
            "source/orders.csv", "source/receipts.csv", "source/customers.json",
            "source/manifest.json"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(folder: Path, names: set[str]) -> dict:
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    if set(manifest["files"]) != names:
        raise ValueError("unexpected manifest entries")
    for name in sorted(names):
        if digest(folder / name) != manifest["files"][name]:
            raise ValueError(f"digest mismatch: {name}")
    return manifest


def reconcile(source: Path) -> list:
    with duckdb.connect() as database:
        for name in ("orders", "receipts"):
            table = database.read_csv(str(source / f"{name}.csv"), all_varchar=True)
            table.create_view(name + "_text")
        database.execute("CREATE VIEW orders AS SELECT order_id, "
                         "CAST(requested_cents AS BIGINT) AS requested_cents FROM orders_text")
        database.execute("CREATE VIEW receipts AS SELECT order_id, leg, status, "
                         "CAST(amount_cents AS BIGINT) AS amount_cents FROM receipts_text")
        return database.execute((HERE / "settled.sql").read_text()).fetchall()


def row_count(path: Path) -> int:
    with path.open(encoding="utf8", newline="") as stream:
        if path.suffix == ".csv":
            return sum(1 for _ in csv.DictReader(stream))
        return len(json.load(stream))


def build(source: Path, out: Path) -> None:
    verified(source, EXPECTED)
    if source.is_relative_to(out) or out.is_relative_to(source) or out.is_relative_to(HERE / "start"):
        raise ValueError("choose a separate output directory")
    rows = reconcile(source)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temporary:
        stage = Path(temporary)
        for name in sorted(EXPECTED | {"manifest.json"}):
            target = stage / "source" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target)
        with (stage / "differences.csv").open("w", newline="", encoding="utf8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["order_id", "requested_cents", "settled_cents", "difference_cents"])
            for order, requested, joined, legs, settled in rows:
                if requested != settled:
                    writer.writerow([order, requested, settled, requested - settled])
        paths = sorted(path for path in stage.rglob("*") if path.is_file())
        hashes = {path.relative_to(stage).as_posix(): digest(path) for path in paths}
        manifest = {"files": hashes, "rule_version": "settled-v1",
                    "batch": digest(source / "manifest.json"),
                    "entries": {name: {"source": name.removeprefix("source/") if name.startswith("source/") else "settled.sql",
                                       "rows": row_count(stage / name) if not name.endswith("manifest.json") else None}
                                for name in hashes}}
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
        if out.exists():
            allowed = set(hashes) | {"manifest.json"}
            if any(p.is_file() and p.relative_to(out).as_posix() not in allowed for p in out.rglob("*")):
                raise ValueError("output contains unrelated files")
        shutil.copytree(stage, out, dirs_exist_ok=True)
    for order, requested, joined, legs, settled in rows:
        print(f"{order} joined={joined} settled_legs={legs} settled_cents={settled} difference={requested-settled}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    try:
        build(args.source.resolve(), args.out.resolve())
    except (OSError, ValueError, KeyError, duckdb.Error) as error:
        parser.exit(1, f"STOP: {error}\n")
