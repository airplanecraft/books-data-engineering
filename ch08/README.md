# Orders, policies and their history

From the companion repository root, activate the Python 3.12 environment from Chapter 4. Install the pinned DuckDB requirement for the input check.

| File | Listing | Command |
|---|---|---|
| run.py | | python ch08/run.py |
| history.py | 8.1 | python ch08/lookup.py |
| lookup.py | | python ch08/lookup.py --when 2026-10-31T23:59:59Z |
| check.py | | python ch08/check.py |

Use python ch08/run.py --from ch07/out for the sequential route. The default reads the matching ch08/start checkpoint. The verified out directory contains the historical terms, transaction records, opening policies, original accepted and rejected lists, upstream raw files and manifests. Each output count and digest appears in manifest.json. For experiments, use --out with a new folder. Practice data are in practice/stores.json. Run the two reference scripts under solutions/ch08 from the repository root.
