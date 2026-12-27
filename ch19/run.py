"""Run the release rehearsal from the code root.
Book: Chapter 19, section 19.1
Run: python ch19/run.py
"""
import duckdb
import argparse
import tempfile
from pathlib import Path
from database import demonstrate, initial
from intake import NAMES, REQUIRED, digest, intake, put, read, verify
from policy import attempt_switch, read_table, export, inspect, revise

HOME = Path(__file__).resolve().parent


def rehearsal(paths, out, work, fail_after=1):
    receipts, inputs = intake(paths)
    data = {name: inputs[n][name] for name, n in zip(NAMES, REQUIRED)}
    mapping = inputs[17]["lineage"]["rows"]
    run = inputs[18]["run"]
    p1 = {"version": "access-v1", "clock": run["clock"], "roles": {n: ["old-store"] for n in NAMES},
          "groups": inputs[17]["permissions"]["groups"], "withdrawals": inputs[14]["lineage"]["withdrawals"]}
    supplement = HOME / "start/supplement"
    if digest(supplement / "withdrawal.json") != read(supplement / "manifest.json")["files"]["withdrawal.json"]:
        raise ValueError("withdrawal receipt mismatch")
    revised, links, p2 = revise(data, mapping, p1, read(supplement / "withdrawal.json"))
    for payload, rows, policy, role in [(data, mapping, p1, "old-store"), (revised, links, p2, "new-store")]:
        reasons = inspect(payload, rows, policy, role)
        if reasons:
            raise ValueError(reasons)
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        root = Path(tmp)
        stale = read(paths[0] / "manifest.json")
        stale["batch"] = "desk-103"
        put(root / "manifest.json", stale)
        try:
            verify(root, 12)
        except ValueError as exc:
            mixed = str(exc)
        else:
            raise ValueError("mixed batch escaped intake")
        sql = initial(run["baseline"])
        db = root / "release.duckdb"
        log = demonstrate(db, sql, data, revised, fail_after)
        db.replace(work / "release.duckdb")
    export(out, "r1", data, mapping)
    export(out, "r2", revised, links)
    with duckdb.connect(str(work / "release.duckdb")) as connection:
        denial = attempt_switch(connection, out, "r1", data, mapping, p2, "new-store")
        log["active"] = connection.execute("SELECT release FROM active").fetchone()[0]
        try:
            read_table(connection, p2, "old-store", "facts")
        except PermissionError:
            old_store = False
        else:
            old_store = True
        new_store = read_table(connection, p2, "new-store", "facts") == len(data["facts"])
    log.update(mixed=mixed, switchback="denied" if denial else "eligible", reasons=denial,
               old_store=old_store, new_store=new_store,
               external_copy="unresolved: previous recipient has not confirmed deletion",
               inputs={str(k): {"version": v["version"], "files": v["files"]} for k,v in receipts.items()})
    (out / "initial.sql").write_bytes(sql.encode())
    for key, value in [("run", run), ("baseline", run["baseline"]), ("changes", inputs[18]["changes"]),
                       ("permissions", p2), ("release-log", log)]:
        put(out / (key + ".json"), value)
    files, counts = {}, {}
    for file in sorted(out.rglob("*")):
        if file.is_file() and file.name != "manifest.json":
            key = file.relative_to(out).as_posix()
            files[key] = digest(file)
            obj = read(file) if file.suffix != ".sql" else {}
            counts[key] = len(obj) if isinstance(obj, list) else 1
    put(out / "manifest.json", {"batch":"desk-104","version":"ch19-v1","source":"ch12+14+16+17+18",
                                 "files":files,"rows":counts})
    return log


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="paths", type=Path, nargs=5)
    args = parser.parse_args()
    paths = args.paths or [HOME / "start" / f"ch{n}" for n in REQUIRED]
    for n, path in zip(REQUIRED, paths):
        print(f"ch{n} source={path.parent.name}/{path.name}")
    result = rehearsal(paths, HOME / "out", HOME / "work")
    for key in ["mixed","failure","after_rollback","held_reader","fresh_reader","old_store","new_store",
                "active","switchback","reasons","external_copy"]:
        print(f"{key}={result[key]}")
