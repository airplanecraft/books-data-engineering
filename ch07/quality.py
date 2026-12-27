"""Apply desk rules to both refund legs and the policy records.
Book: Chapter 7, section 7.1
Run: python ch07/run.py
"""
import csv
from collections import Counter
from datetime import datetime

import duckdb

from bundles import read


def assess(five, six, extra):
    control = read(extra / "control.json")
    policies = read(extra / "records.json")
    order, requested, currency = duckdb.connect().execute(
        "SELECT order_id, requested_cents, currency FROM read_parquet(?)",
        [str(five / "parquet/orders.parquet")]).fetchone()
    if currency != control["currency"] or any(
            row["currency"] != currency for row in policies if row["type"] == "payment"):
        raise ValueError("currency conflict: hold batch")
    events = read(six / "events.json")
    watermark = max(datetime.fromisoformat(e["arrived_at"]) for e in events)
    age = (datetime.fromisoformat(control["as_of"]) - watermark).total_seconds()
    if not 0 <= age <= control["max_age_seconds"]:
        raise ValueError("feed outside freshness window: hold batch")
    with (six / "receipts.csv").open(newline="") as stream:
        legs = list(csv.DictReader(stream))
    # region: refund
    keys = [(r["order_id"], r["leg"]) for r in legs]
    if len(set(keys)) != len(keys) or any(o != order for o, leg in keys):
        raise ValueError("ambiguous refund key: hold batch")
    if sum(int(r["amount_cents"]) for r in legs) != requested:
        raise ValueError("refund total differs: hold batch")
    # endregion
    applications = [r for r in policies if r.get("order_id") == order and r["type"] == "application"]
    if len(applications) != 1:
        raise ValueError("ambiguous application for order: hold batch")
    for leg in legs:
        changes = [e for e in events if e["operation"] == "set_status"
                   and (e["order_id"], e["leg"]) == (order, leg["leg"])]
        change = max(changes, key=lambda e: e["position"], default={})
        policies.append(dict(leg, type="refund", id=order + "-" + leg["leg"],
                             policy_id=applications[0]["policy_id"], currency=currency,
                             amount_cents=int(leg["amount_cents"]),
                             effective_at=change.get("effective_at"), arrived_at=change.get("arrived_at")))
    ids = Counter((r["type"], r["id"]) for r in policies)
    if any(value > 1 for value in ids.values()):
        raise ValueError("duplicate business key: hold batch")
    # region: route
    known = {r["id"] for r in policies if r["type"] == "policy"}
    accepted, rejected = [], []
    for row in policies:
        if row["policy_id"] in known:
            accepted.append(row)
        else:
            rejected.append(dict(row, reason="policy reference missing"))
    # endregion
    return accepted, rejected
