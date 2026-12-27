# Point-in-time queries and business evidence

Activate the book environment in the repository root. Run `python ch11/run.py` followed by `python ch11/check.py`. For a sequential build use `python ch11/run.py --from ch10/out`. Both commands verify the complete source package. Store changed runs at a fresh path with `--out`.

| File | Listing | Purpose |
|---|---|---|
| evidence.py | 11.1 | Resolve contract revisions at the business instant and cutoff |
| evidence.py | 11.2 | Select receipt revisions per leg |
| start/supplement/registry.json | | Original registration dates and premium records |
| start/supplement/amendments.json | | Dated corrections and a deliberately disputed revision |
| start/supplement/ledger.json | | Independent payment and renewal observations |
| start/supplement/queries.json | | Seven dated questions |
| out/answers.json | | Scoped answer and any withholding reason |
| out/revisions.json | | Contract revision candidates, including the dispute |
| solutions/ch11/ | | Boundary replay and library transfer exercise |
