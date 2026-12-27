# Monitoring and cost

Use the repository root and its activated Python 3.12 environment. The default input is start/upstream, a fixed Chapter 19 package. The supplement defines the changed count and clock scenarios.

| File | Listing | Run |
|---|---|---|
| run.py | 20.1 | python ch20/run.py |
| measure.py | 20.2 | python ch20/run.py --from ch19/out |
| capacity.py | | python ch20/capacity.py --volume-bytes 30 --deadline-ms 25 |
| check.py | | python ch20/check.py |

Use --copies 2 and --out ch20/work/double for a larger trial. Each run replaces work/measurements.json. Run capacity.py against the matching --out immediately. Peak memory measures traced Python allocations during the copy loop. File counters measure logical payload; staged files accumulate until the end of each route. The budget models a later independent export alongside the old copy and these staged files.
