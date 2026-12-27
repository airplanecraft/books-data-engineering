# Evaluation datasets for agents

Run from the companion repository root with Python 3.12. The standard library is sufficient. The default input is the verified Chapter 15 copy in ch16/start/ch15. The synthetic internal quality-desk evaluation permission and group cutoff are in ch16/start/supplement.

| File | Use |
|---|---|
| probe.py | python ch16/probe.py |
| rules.py | Listing 16.1, evidence and path checks |
| run.py | python ch16/run.py |
| check.py | python ch16/check.py |
| appointment.py | python ch16/appointment.py --proposal ch16/proposal.json |

For a sequential build pass `--from ch15/out` to both run.py and check.py. Both accept `--out` and `--policy` for experiments in separate directories. A standard run yields nine cases and thirteen accepted reference paths. eval.json is an examiner-side release, and comparison.json contains reserved text. The next chapter receives the complete internal package.

Practice files are appointment.json (fixed task) and proposal.json (editable copy). Reference answers are in solutions/ch16. Run the focused tests with `python -m unittest discover -s tests -p test_ch16.py`.
