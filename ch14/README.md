# Hybrid retrieval and contract citations

From the companion repository root, use Python 3.12. The fixtures run offline with the standard library.

| File | Listing | Purpose and command |
|---|---|---|
| retrieve.py | 14.1, 14.2, 14.3 | Cosine, gates and reciprocal ranks. Inspect with `python ch14/inspect_query.py`. |
| inspect_query.py | | Compare permitted rankings for one fixture with `python ch14/inspect_query.py premium-now`. |
| run.py | | Build from the standalone checkpoint with `python ch14/run.py` or use `--from ch13/out`. |
| check.py | | Verify all five output files and replay with `python ch14/check.py`. |
| files.py | | Verify manifests used by both entry points. |

Expect four hybrid hits, three lexical hits and zero forbidden appearances across seven queries. The corpus and the inspector are for controlled use. Reproduce the independent tasks with `python solutions/ch14/withdrawal.py` and `python solutions/ch14/library.py`.
