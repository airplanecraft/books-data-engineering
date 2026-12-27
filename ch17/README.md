# Training data screening and leakage prevention

Run from the companion repository root in the book's Python environment.

| File | Listing | Run |
|---|---|---|
| run.py | | python ch17/run.py |
| check.py | | python ch17/check.py |
| screening.py | 17.1 | python ch17/compare.py |
| compare.py | | python ch17/compare.py |
| withdraw.py | | python ch17/withdraw.py F503.1 --to ch17/work/withdrawn |
| files.py | | python ch17/check.py |

Use --from ch16/out with run.py for the sequential input. The default reads start/ch16. Use --supplement ch17/work/withdrawn --out ch17/work/rebuilt for the withdrawal experiment. Keep the entire out directory under desk access. The only file intended for the approved training consumer is train.jsonl. Exercise solutions are in solutions/ch17.
