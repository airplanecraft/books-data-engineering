"""Check the identities of the teaching fixtures and count their records.
Book: Chapter 6, section 6.4
Run: python ch06/check.py
"""
import csv
import hashlib
import io
import json
from pathlib import Path

UPSTREAM = {"orders.csv", "receipts.csv", "customer_map.csv", "roles.csv",
            "source/orders.csv", "source/receipts.csv", "source/customers.json",
            "source/manifest.json"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encode(value: object) -> bytes:
    return (json.dumps(value, indent=2) + "\n").encode("utf-8")


def records(name: str, data: bytes) -> int:
    if name.endswith(".csv"):
        return sum(1 for _ in csv.DictReader(io.StringIO(data.decode())))
    value = json.loads(data)
    if isinstance(value, list):
        return len(value)
    return len(value["events"]) if "events" in value else 1


def checked(folder: Path, names: set, signature: str | None = None) -> dict:
    raw = (folder / "manifest.json").read_bytes()
    if signature and digest(raw) != signature:
        raise ValueError("unexpected Chapter 3 manifest")
    hashes = json.loads(raw)["files"]
    if set(hashes) != names:
        raise ValueError("unexpected input manifest entries")
    result = {"manifest.json": raw}
    for name in sorted(names):
        data = (folder / name).read_bytes()
        if digest(data) != hashes[name]:
            raise ValueError(f"input digest mismatch: {name}")
        result[name] = data
    return result


def csv_bytes(rows: list) -> bytes:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["order_id", "leg", "amount_cents", "status"],
                            lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode()
