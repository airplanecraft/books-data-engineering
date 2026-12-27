# Snapshots and incremental capture

Use Python 3.12 in the companion repository root. All inputs are synthetic local files.

| File | Listing | Command |
| --- | --- | --- |
| run.py | 6.1 | python ch06/run.py |
| inspect_page.py | 6.2 | python ch06/inspect_page.py |
| replay.py | 6.3, 6.4, 6.5 | python ch06/run.py --from ch03/out |
| check.py | | python ch06/check.py |

The baseline check prints `verified files=16 end_position=103`. Keep out for Chapter 7. The first run copies start to work. To use a different feed, pass --feed and a fresh --out. Files in challenge are independent complete feeds. Reference solutions are in solutions/ch06.
