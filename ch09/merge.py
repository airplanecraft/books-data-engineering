"""Resolve event identity, immutable revisions and the latest state.
Book: Chapter 9, section 9.1
Run: python ch09/run.py
"""
import csv
import duckdb
from files import HERE, read


def notifications(source):
    with (source / "raw/ch06/source/receipts.csv").open(newline="") as stream:
        rows = [dict(event_id="snapshot-" + r["leg"], case_id=r["order_id"], leg=r["leg"],
                     rev=1, status=r["status"], amount_cents=int(r["amount_cents"]))
                for r in csv.DictReader(stream)]
    for event in read(source / "raw/ch06/events.json"):
        if event["operation"] == "set_status":
            original = next(r for r in rows if (r["case_id"], r["leg"]) ==
                            (event["order_id"], event["leg"]))
            updated = dict(original, event_id=str(event["position"]), rev=2, status=event["status"])
            rows.extend([updated, updated.copy()])  # Simulate a transport retry.
    return rows


def key(row):
    return row["case_id"], row["leg"]


def apply(rows, seen, revisions, current):
    # region: merge
    for row in rows:
        identity = row["event_id"]
        if identity in seen and seen[identity] != row:
            raise ValueError(f"event conflict: {identity}")
        seen[identity] = row
        version = (*key(row), row["rev"])
        payload = row["status"], row["amount_cents"]
        if version in revisions and revisions[version] != payload:
            raise ValueError(f"revision conflict: {version}")
        revisions[version] = payload
        previous = current.get(key(row))
        if previous is None or previous["rev"] < row["rev"]:
            current[key(row)] = {k: v for k, v in row.items() if k != "event_id"}
    # endregion


def full(rows):
    with duckdb.connect() as db:
        db.execute("create table events(event_id varchar, case_id varchar, leg varchar, "
                   "rev integer, status varchar, amount_cents integer)")
        db.executemany("insert into events values (?,?,?,?,?,?)",
                       [[r[k] for k in ("event_id","case_id","leg","rev","status","amount_cents")]
                        for r in rows])
        cursor = db.execute((HERE / "baseline/full.sql").read_text())
        names = [c[0] for c in cursor.description]
        return [dict(zip(names, row)) for row in cursor.fetchall()]
