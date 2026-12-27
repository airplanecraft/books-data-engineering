"""Check stored bytes, source records and per-key Parquet values.
Book: Chapter 5, section 5.4
Run: python ch05/check.py
"""
import argparse
from pathlib import Path

import duckdb
from storage import HERE, INCOMING, TABLES, compare, digest, table, verified


def check(out: Path) -> None:
    names = {"upstream/" + n for n in INCOMING | {"manifest.json"}}
    names.update("parquet/" + Path(n).stem + ".parquet" for n in TABLES)
    names.update({"supplement/manifest.json", "supplement/readings.csv"})
    names.update("months/month=2026-" + n + "/data_0.parquet" for n in ("03", "04"))
    manifest = verified(out, names)
    verified(out / "upstream", INCOMING)
    verified(out / "supplement", {"readings.csv"})
    if manifest["batch"] != digest(out / "upstream/manifest.json"):
        raise ValueError("input batch mismatch")
    with duckdb.connect() as db:
        for name, key in TABLES.items():
            original = table(db, out / "upstream" / name)
            stored = db.read_parquet(str(out / "parquet" / (Path(name).stem + ".parquet")))
            compare(db, original, stored, key)
        db.read_csv(str(out / "supplement/readings.csv")).create_view("readings")
        monthly = db.sql((HERE / "months.sql").read_text())
        stored = db.read_parquet(str(out / "months/*/*.parquet"), hive_partitioning=True)
        compare(db, monthly, stored, "reading_id")
    print(f"verified files={len(names)}; keyed comparisons=6")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    try:
        check(parser.parse_args().out)
    except (OSError, ValueError, KeyError, duckdb.Error) as error:
        parser.exit(1, f"STOP: {error}\n")
