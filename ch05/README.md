# Parquet storage and reading

From the companion repository root, activate the Chapter 4 Python 3.12 environment with DuckDB 2.0.1. Use the following offline commands.

    python ch05/run.py
    python ch05/query.py
    python ch05/query.py --explain
    python ch05/check.py

Use `--from ch04/out` on run.py for the sequential route. The packaged checkpoint contains exactly the upstream files plus a separately inventoried teaching supplement with three water readings. Their observation dates are independent of the refund. The complete checked output goes to ch05/out. With an alternative --out, pass the same directory to query.py and check.py.

Practice answers are query files. Pass --sql solutions/ch05/march.sql or --sql solutions/ch05/station.sql to query.py, with and without --explain. Run tests with python -m unittest discover -s tests -p test_ch05.py.

| File | Listing |
| --- | --- |
| receipts.py | 5.1 |
| run.py | 5.2 |
| months.sql | 5.3 |
| april.sql | 5.4 |
