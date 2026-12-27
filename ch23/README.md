# Harbor handoff
At the companion root use the Chapter 4 environment, Python 3.12 with DuckDB 2.0.1. The recorded run used Python 3.12.12. No online service or model is used. For an air-gapped receiver, provision this environment before disconnecting. requirements.txt pins the only third-party package. Disconnect networking before the manual rehearsal.

1. Run `python ch23/run.py --stage intake`. Record the missing page before opening the repair.
2. Run `python ch23/run.py --stage build`. Inspect work/candidate. Keep restricted.json on the controlled side.
3. Run `python ch23/run.py --stage release`. This resets work/release.duckdb from the shipped closed old database, attempts an interrupted release, retries and refuses an unsafe rollback. Keep other connections to this scratch file closed when restarting.
4. Run `python ch23/check.py`. Give work/handoff.zip to the next operator, with this interpreter already installed. Unpack in a new directory, put the sender copy away, and hide evidence until comparison. Repeat the three commands from the directory containing ch23. Compare work/accepted.json with the decisions card. To repeat the automated replay and inventory check, restore evidence and run check.py.

The records are synthetic. A teaching receiver gets all restricted evidence. Do not distribute a real controlled mapping or archived training export to a general reader. This example tests a caught interruption between writes in one DuckDB database. The archive is outside its transaction.

| File | Listing | Purpose |
|---|---|---|
| tables.py | 23.1 | Check repeated receipt IDs |
| tables.py | 23.2 | Validate training clearance |
