"""Read one receipt column back from the new Parquet file.
Book: Chapter 5, section 5.1
Run: python ch05/receipts.py
"""
from pathlib import Path

import duckdb

path = Path(__file__).resolve().parent / "out/parquet/receipts.parquet"
# region: amounts
with duckdb.connect() as db:
    receipts = db.read_parquet(str(path))
    print(receipts.columns)
    print(receipts.project("amount_cents").order("amount_cents").fetchall())
# endregion
