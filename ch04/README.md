# Reconciliation with DuckDB and SQL

From the repository root use Python 3.12.12 with duckdb==2.0.1 installed in .venv. Activate it before running these commands.

| File | Listing | Run or inspect |
|---|---|---|
| select.sql | 4.1 | python ch04/query.py |
| filter.sql | 4.2 | python ch04/query.py --sql ch04/filter.sql |
| group.sql | 4.3 | python ch04/query.py --sql ch04/group.sql |
| settled.sql | 4.4 | python ch04/run.py |
| run.py | | python ch04/run.py --from ch03/out |
| check.py | | python ch04/check.py |
| classroom.py | | python ch04/classroom.py |

The baseline prints settled_cents=6000 and difference=4000. Use `python ch04/query.py --csv ch04/gauge.csv --sql ch04/null.sql` for the missing reading. The classroom files are in practice/. Reference answers are in solutions/ch04/.
