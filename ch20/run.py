"""Build the same candidate through two measured routes.
Book: Chapter 20, section 20.1
Run: python ch20/run.py
"""
import argparse
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from files import HERE, REQUIRED, read, scenario, sha, verify, write
from measure import measure, prepare


# region: alerts
def assess(run, clock, limit):
    observed = datetime.fromisoformat(clock)
    covered = datetime.fromisoformat(run["covered"])
    age = int((observed - covered).total_seconds())
    signals = []
    if run["task"] != "success":
        signals.append("task failed")
    if run["expected"] and age > limit:
        signals.append("stale coverage")
    return dict(name=run["name"], age_s=age, signals=signals)
# endregion


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start/upstream")
    parser.add_argument("--copies", type=int, default=1)
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    if args.copies < 1:
        parser.error("copies must be positive")
    verify(args.source, REQUIRED, "ch19-v1")
    spec = scenario()
    upstream = read(args.source / "run.json")
    if upstream["checkpoint"] != "package":
        raise ValueError("input run is incomplete")
    with duckdb.connect() as db:
        db.execute((args.source / "initial.sql").read_text())
        baseline = db.execute("SELECT key,rows FROM baseline ORDER BY key").fetchall()
    if dict(baseline) != {r["key"]: r["rows"] for r in read(args.source / "baseline.json")}:
        raise ValueError("initial database and baseline disagree")
    work = HERE / "work"
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work) as temp:
        root = Path(temp)
        inputs = prepare(root, baseline, read(args.source / "changes.json"), spec, args.copies)
        full, fm = measure(root, "full", *inputs)
        inc, im = measure(root, "incremental", *inputs)
        if full != inc:
            raise ValueError("candidate content differs")
        old_size = sum(p.stat().st_size for p in inputs[0].iterdir())
    summary = dict(parts=len(full), values={k:int(v) for k,v in sorted(full.items())},
                   old_bytes=old_size, candidate_bytes=sum(map(len, full.values())),
                   equal=full == inc, changed_parts=im["parts"])
    alerts = [assess(r, spec["clock"], spec["age_limit_s"]) for r in spec["runs"]]
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out / "summary.json", summary)
    write(args.out / "alerts.json", alerts)
    names = ["summary.json", "alerts.json"]
    write(args.out / "manifest.json", dict(batch="desk-104", version="ch20-v1", source="ch19-v1",
          files={k:sha(args.out/k) for k in names}, rows=dict(zip(names,[1,len(alerts)]))))
    write(work / "measurements.json", {"full":fm, "incremental":im, "copies":args.copies})
    print(f"parts={len(full)} changed={im['parts']} equal={full == inc}")
    for r in alerts:
        print(f"{r['name']}: {r['age_s']}s | {', '.join(r['signals']) or 'quiet'}")


if __name__ == "__main__":
    main()
