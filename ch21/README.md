# Continuous changes and out-of-order events

From the repository root, activate Python 3.12. The replay uses the standard library.

| File | Listing | Run |
|---|---|---|
| replay.py | 21.1 | python ch21/run.py |
| run.py | | python ch21/run.py --from ch18/out |
| check.py | | python ch21/check.py |
| ../solutions/ch21/allowance.py | | python solutions/ch21/allowance.py |
| ../solutions/ch21/device.py | | python solutions/ch21/device.py |

The ordinary command reads start/upstream and start/supplement. Inspect out/journal.json for before-and-after values and out/windows.json for totals. Use --out to choose a separate result directory for run.py and check.py. Pass the same --from to both when using your Chapter 18 package. This optional branch supplies no main-line inputs.
