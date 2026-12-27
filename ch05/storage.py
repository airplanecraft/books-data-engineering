"""Convert and compare the logical rows in a portable batch.
Book: Chapter 5, section 5.4
Run: python ch05/run.py
"""
import csv
import hashlib
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
TABLES = {
    "source/orders.csv": "order_id",
    "source/receipts.csv": "order_id, leg",
    "source/roles.csv": "order_id, role",
    "source/customer_map.csv": "source, local_id",
    "differences.csv": "order_id",
}
INCOMING = set(TABLES) | {"source/manifest.json", "source/source/customers.json",
                          "source/source/orders.csv", "source/source/receipts.csv",
                          "source/source/manifest.json"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(folder: Path, names: set[str]) -> dict:
    manifest = json.loads((folder / "manifest.json").read_text())
    if set(manifest["files"]) != names:
        raise ValueError("unexpected manifest entries")
    for name in sorted(names):
        if digest(folder / name) != manifest["files"][name]:
            raise ValueError(f"digest mismatch: {name}")
    return manifest


def table(db: duckdb.DuckDBPyConnection, path: Path) -> duckdb.DuckDBPyRelation:
    raw = db.read_csv(str(path), all_varchar=True)
    columns = [f'CAST("{name}" AS BIGINT) AS "{name}"' if name.endswith("_cents")
               else f'"{name}"' for name in raw.columns]
    return raw.project(", ".join(columns))


def compare(db: duckdb.DuckDBPyConnection, original: duckdb.DuckDBPyRelation,
            stored: duckdb.DuckDBPyRelation, key: str) -> None:
    if original.columns != stored.columns or original.types != stored.types:
        raise ValueError("column names or types changed")
    if original.order(key).fetchall() != stored.order(key).fetchall():
        raise ValueError(f"rows differ when ordered by {key}")


def count_rows(db: duckdb.DuckDBPyConnection, path: Path) -> int | None:
    if path.name == "manifest.json":
        return None
    if path.suffix == ".parquet":
        return db.read_parquet(str(path), hive_partitioning=False).count("*").fetchall()[0][0]
    if path.suffix == ".json":
        return len(json.loads(path.read_text()))
    with path.open(newline="") as stream:
        return sum(1 for _ in csv.DictReader(stream))
