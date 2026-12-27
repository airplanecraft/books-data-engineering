# Consistent releases and recovery

Run from the repository root in the Python 3.12 environment with DuckDB installed.

| File | Listing | Run |
|---|---|---|
| run.py | | python ch19/run.py |
| intake.py | | python ch19/run.py --from ch12/out ch14/out ch16/out ch17/out ch18/out |
| database.py | 19.1 | python ch19/run.py |
| policy.py | | python ch19/run.py |
| practice.py | | python ch19/practice.py --after 1 |
| check.py | | python ch19/check.py |

The five inputs are facts, corpus, evaluation, training and the scheduler package. Snapshots live in start/ch12 through start/ch18 (only the five named chapters). Start/supplement holds the issued group withdrawal. Read out/release-log.json alongside out/permissions.json. Current restricted exports are under out/exports/r2. Controlled mappings remain separate. The local database is work/release.duckdb. The initial database can be recreated from out/initial.sql. Run exercises from the same root with python solutions/ch19/interruption.py or python solutions/ch19/second_group.py. Each uses a temporary database.
