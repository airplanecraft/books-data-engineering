# Batch orchestration and backfills

Activate Python 3.12 in the repository root. Run all commands from that directory.

| File | Listing | Run |
|---|---|---|
| manual.py | | python ch18/manual.py capture |
| tasks.py | | python ch18/manual.py validate |
| manual.py | | python ch18/manual.py package |
| engine.py | 18.1 | python ch18/run.py --failures 1 |
| run.py | | python ch18/run.py --from ch10/out |
| check.py | | python ch18/check.py |
| backfill.py | | python ch18/backfill.py |

The default build uses start/upstream. A manual run uses work/manual for persistent progress. Repeat the three manual commands with a fresh copy to see the progression again. Automatic runs start fresh. Use --out to choose another package directory. The isolated repair exercise uses work/week and accepts --week for a fresh directory.
