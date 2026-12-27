"""Build order, receipt, and role tables from a verified input batch.
Book: Chapter 3, section 3.3
Run: python ch03/run.py
"""
import csv
import json
from io import StringIO


def csv_rows(data: bytes) -> list[dict]:
    return list(csv.DictReader(StringIO(data.decode("utf-8-sig"))))


def csv_bytes(rows: list[dict], fields: list[str]) -> bytes:
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


# region: unique
def index_rows(rows: list[dict], fields: tuple[str, ...]) -> dict:
    index = {}
    for row in rows:
        key = tuple(row[field] for field in fields)
        if any(value is None or value == "" for value in key):
            raise ValueError(f"empty key in {fields}")
        if key in index:
            raise ValueError(f"duplicate {fields}: {key}")
        index[key] = row
    return index
# endregion


def make_tables(inputs: dict[str, bytes], mapping: bytes) -> tuple[dict, list]:
    orders = csv_rows(inputs["orders.csv"])
    receipts = csv_rows(inputs["receipts.csv"])
    assignments = json.loads(inputs["customers.json"])
    people = csv_rows(mapping)
    order_index = index_rows(orders, ("order_id",))
    index_rows(receipts, ("order_id", "leg"))
    index_rows(assignments, ("order_id", "role", "source", "local_id"))
    for row in receipts + assignments:
        if (row["order_id"],) not in order_index:
            raise ValueError(f"unknown order: {row['order_id']}")
    if any(not row["customer_id"] for row in people):
        raise ValueError("empty customer_id in mapping")

    # region: lookup
    by_source = index_rows(people, ("source", "local_id"))
    roles = []
    for assignment in assignments:
        pair = (assignment["source"], assignment["local_id"])
        match = by_source.get(pair)
        roles.append({
            **assignment,
            "customer_id": match["customer_id"] if match else "",
            "review": "mapped" if match else "needs_review",
        })
    # endregion
    fields = ["order_id", "role", "source", "local_id", "customer_id", "review"]
    tables = {"orders.csv": inputs["orders.csv"], "receipts.csv": inputs["receipts.csv"],
              "customer_map.csv": mapping, "roles.csv": csv_bytes(roles, fields)}
    return tables, roles
