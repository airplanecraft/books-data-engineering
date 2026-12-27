# What the refund receipts prove

Run from the companion root in Python 3.12. On Windows substitute `py -3.12` for `python3.12`.

| File | Listing | Purpose and command |
|---|---|---|
| start/order.json | 1.1 | Original TR-104 input for the main run |
| run.py | 1.2 | Count settled legs with `python3.12 ch01/run.py` |
| check.py | | Compare saved bytes and fingerprint with `python3.12 ch01/check.py` |
| challenge/start/*.json | | Select a card with `--case willow` or `--case harbor` |

The baseline prints `confirmed=60 USD`. Use `--case demo` to create and rerun an editable copy. Solutions are in `solutions/ch01/`.
