"""Inspect a monthly question, its answer and its planned file scan.
Book: Chapter 5, section 5.3
Run: python ch05/query.py
"""
import argparse
from pathlib import Path

import duckdb
from storage import HERE


def query(folder: Path, sql: Path, explain: bool) -> None:
    with duckdb.connect() as db:
        files = str(folder / "months/*/*.parquet")
        db.read_parquet(files, hive_partitioning=True).create_view("gauges")
        question = sql.read_text()
        if explain:
            print(db.execute("EXPLAIN " + question).fetchone()[1].strip())
        else:
            answer = db.execute(question)
            print(" | ".join(column[0] for column in answer.description))
            for row in answer.fetchall():
                print(" | ".join(map(str, row)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--sql", type=Path, default=HERE / "april.sql")
    parser.add_argument("--explain", action="store_true")
    args = parser.parse_args()
    query(args.out, args.sql, args.explain)
