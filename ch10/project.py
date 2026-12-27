"""Project only the fields needed for dated evidence and desk views.
Book: Chapter 10, section 10.2
Run: python ch10/run.py
"""
import csv
from files import read


def select(row, fields):
    return {key: row[key] for key in fields.split() if key in row}


def csv_rows(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def evidence(source):
    raw = source / "raw/ch06"
    orders = csv_rows(raw / "source/orders.csv")
    for row in orders:
        row["requested_cents"] = int(row["requested_cents"])
    snapshot_time = read(raw / "supplement/snapshot.json")["cursor"][0]
    changes = {str(r["position"]): r for r in read(raw / "events.json")}
    refunds = {}
    for row in read(source / "notifications.json"):
        if row["case_id"] not in {o["order_id"] for o in orders}:
            continue
        event = row["event_id"]
        change = changes.get(event)
        if change is None and event != "snapshot-" + row["leg"]:
            raise ValueError("missing timing evidence")
        refunds[event] = dict(select(row, "event_id leg rev status amount_cents"),
                              order_id=row["case_id"], known_at=change["arrived_at"] if change else snapshot_time,
                              effective_at=change["effective_at"] if change else None)
    return dict(orders=[select(r, "order_id requested_cents currency") for r in orders],
                contracts=[select(r, "policy_id product effective_at term_key") for r in read(source/"policies.json")],
                history=[select(r, "policy_id valid_from valid_to term_key coverage_cents version_key source_id")
                         for r in read(source/"history.json")],
                payments=[select(r, "id policy_id order_id amount_cents currency") for r in read(source/"facts.json")
                          if r["type"] == "payment"],
                applications=[select(r, "id policy_id order_id application_type") for r in read(source/"accepted.json")
                              if r["type"] == "application"],
                refunds=list(refunds.values()))


def allowed(grant, clock, purpose):
    # region: grant
    active = grant["starts"] <= clock < grant["expires"]
    return (grant["purpose"] == purpose and active
            and (grant["withdrawn"] is None or clock < grant["withdrawn"]))
    # endregion


def views(source, settings, aliases):
    roles = csv_rows(source / "raw/ch06/source/roles.csv")
    result = {}
    for grant in settings["grants"]:
        purpose = grant["purpose"]
        if not allowed(grant, settings["clock"], purpose):
            continue
        rows = []
        for row in roles:
            if row["order_id"] != grant["order_id"]:
                continue
            subject = aliases[row["customer_id"]]
            if grant["role"] == "customer" and subject != grant["subject"]:
                continue
            # region: project
            fields = {"customer": "order_id role", "agent": "order_id role",
                      "quality": "role"}
            item = select(row, fields[grant["role"]])
            if grant["role"] == "agent":
                item["subject"] = subject
            rows.append(item)
            # endregion
        result[grant["role"] + "/" + purpose] = rows
    return result
