# Data quality and quarantine

From the companion repository root activate Python 3.12.12 with DuckDB 2.0.1.

| File | Listing | Run or inspect |
|---|---|---|
| quality.py | 7.1, 7.2 | python ch07/run.py |
| run.py | | python ch07/run.py --from ch05/out ch06/out |
| check.py | | python ch07/check.py |
| practice.py | | python ch07/practice.py repair --dest ch07/work/repair |

The standalone checkpoint uses start/ch05 and start/ch06. Each delivery has a fixed file inventory. An unchecked folder, missing file, or changed digest stops the run. The supplement contains synthetic desk records and a business clock. The expected baseline prints accepted=9 rejected=1. Check the two output files and raw inputs under out/. For changed deliveries choose a new --out path.

Exercise 1 uses solutions/ch07/compare.py. Exercise 2 uses solutions/ch07/hold.py. Run the chapter tests with python -m unittest discover -s tests -p test_ch07.py.
