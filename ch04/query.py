"""Run a saved SQL question against a chosen CSV file.
Book: Chapter 4, section 4.2
Run: python ch04/query.py
"""
import argparse
from pathlib import Path
import duckdb

HERE = Path(__file__).resolve().parent

# region: query
def query(source: Path, question: Path) -> None:
    with duckdb.connect() as database:
        database.read_csv(str(source), header=True).create_view("records")
        result = database.execute(question.read_text(encoding="utf8"))
        print(" | ".join(column[0] for column in result.description))
        for row in result.fetchall():
            print(" | ".join("NULL" if value is None else str(value) for value in row))
# endregion


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=HERE / "start/receipts.csv")
    parser.add_argument("--sql", type=Path, default=HERE / "select.sql")
    args = parser.parse_args()
    query(args.csv, args.sql)
