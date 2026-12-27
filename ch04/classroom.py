"""Run a saved SQL question against the practice classroom files.
Book: Chapter 4, section 4.4
Run: python ch04/classroom.py
"""
import argparse
from pathlib import Path
import duckdb

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--sql", type=Path, default=HERE / "practice/roster.sql")
args = parser.parse_args()
with duckdb.connect() as database:
    for name in ("roster", "submissions"):
        database.read_csv(str(HERE / "practice" / f"{name}.csv")).create_view(name)
    for row in database.execute(args.sql.read_text(encoding="utf8")).fetchall():
        print(" | ".join("NULL" if value is None else str(value) for value in row))
