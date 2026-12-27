"""Check the output inventory, counts and limits on disclosed fields.
Book: Chapter 10, section 10.4
Run: python ch10/check.py
"""
import argparse
from pathlib import Path
from files import HERE, read, verify
from run import NAMES

FIELDS = {"orders": "order_id requested_cents currency", "contracts": "policy_id product effective_at term_key",
          "payments": "id policy_id order_id amount_cents currency",
          "history": "policy_id valid_from valid_to term_key coverage_cents version_key source_id",
          "applications": "id policy_id order_id application_type",
          "refunds": "event_id leg rev status amount_cents order_id known_at effective_at"}


def check(out):
    verify(out, NAMES, "ch10-v1", "ch09")
    dated = read(out/"asof.json")
    if set(dated) != set(FIELDS):
        raise ValueError("unexpected evidence table")
    for table, fields in FIELDS.items():
        if any(set(row) - set(fields.split()) for row in dated[table]):
            raise ValueError("unexpected field in " + table)
    views = read(out/"views.json")
    for name, rows in views.items():
        role, purpose = name.split("/")
        fields = {"agent": {"order_id", "role", "subject"}, "customer": {"order_id", "role"}, "quality": {"role"}}
        if any(set(row) != fields[role] for row in rows):
            raise ValueError("view fields differ: " + purpose)
    print("evidence tables:", ", ".join(sorted(dated)))
    for key, rows in sorted(views.items()):
        print(key, len(rows))
    print("unresolved:", [r["copy"] for r in read(out/"copies.json") if r["disposition"] == "unresolved"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    check(parser.parse_args().out)
