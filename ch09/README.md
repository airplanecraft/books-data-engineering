# Incremental merges and split refunds

Start in the companion repository root. Use Python 3.12 with the pinned requirements.txt installed. Run the following offline after activation.

| File | Listing | Run or inspect |
|---|---|---|
| baseline/full.sql | 9.1 | python ch09/run.py |
| merge.py | 9.2 | python ch09/practice.py ch09/start/supplement/events.json |
| run.py | | python ch09/run.py --from ch08/out |
| check.py | | python ch09/check.py |
| practice.py | | python ch09/practice.py ch09/practice/conflict.json |

The default input is start/upstream, a verified Chapter 8 delivery. start/supplement contains three subscription messages. The build keeps all earlier evidence and adds notifications.json and current.json. The deliberately repeated settled notice raises the delivery sum to 14000 cents. The current leg sum is 10000 cents. See solutions/ch09 for two independent practice cases.
