# Data grain and customer identity

Run from the companion repository root using Python 3.12. All inputs are synthetic. Standard library only, offline.

| File | Listing | Command and purpose |
| --- | --- | --- |
| run.py | | python3.12 ch03/run.py builds ch03/out from the bundled checkpoint |
| tables.py | 3.1 and 3.3 | Used by run.py to enforce keys and resolve role holders |
| read_lines.py | 3.2 | python3.12 ch03/read_lines.py reads the invoice header and first line |
| duplicate.py | | python3.12 ch03/duplicate.py prints the conflicting receipt key |
| check.py | | python3.12 ch03/check.py verifies the output |
| start/supplement/customer_map.csv | | Synthetic confirmed source-to-customer assignments |

For a continuous run use `python3.12 ch03/run.py --from ch02/out`. Expected baseline includes `payer billing 81 C-408 mapped`. Use a separate output directory for experiments (`--out ch03/work/trial`). Original input files and their manifest are retained under out/source. Output CSV files use UTF-8.

Run the exercises with `python3.12 solutions/ch03/review.py` and `python3.12 solutions/ch03/invoices.py`. To check edited invoice rows, pass their CSV path as the argument to invoices.py. A duplicate pair exits with status 1 and identifies both item descriptions if they differ. Run tests with `python3.12 -m unittest discover -s tests -p test_ch03.py`.
