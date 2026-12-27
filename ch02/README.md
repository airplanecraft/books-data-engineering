# Data contracts and field normalization

Run from the companion code root with Python 3.12. The examples use its standard library.

| File | Listing | Purpose | Command |
|---|---|---|---|
| run.py | | Build the three-file handoff | `python3.12 ch02/run.py` |
| run.py | | Import the previous handoff | `python3.12 ch02/run.py --from ch01/out` |
| convert.py | 2.1 | Inspect names produced from work | `python3.12 ch02/convert.py` |
| check.py | | Compare work and out | `python3.12 ch02/check.py` |
| examples.py | 2.2, 2.3 | Inspect a missing date and read a clock | `python3.12 ch02/examples.py` |
| read_claims.py | 2.4 | Inspect source timestamps | `python3.12 ch02/read_claims.py` |

The standard conversion prints `TR-104,B,4000,accepted`. Keep your edits under work. For a fresh attempt, rename work to an unused name, then run again. The separate role export is in start/supplement. Expense inputs are in challenge and example answers in solutions/ch02.
