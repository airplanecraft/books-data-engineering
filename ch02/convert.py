"""Read a working order and format the three handoff files.
Book: Chapter 2, section 2.2
Run: python ch02/convert.py
"""
import csv
import io
import json
from decimal import Decimal
from pathlib import Path

ROLE_FIELDS = ["order_id", "source", "local_id", "role"]


def required(record: dict, name: str) -> object:
    if not isinstance(record, dict) or name not in record:
        raise ValueError(f"missing field: {name}")
    return record[name]


def text_field(record: dict, name: str) -> str:
    value = required(record, name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} requires nonempty text")
    return value


# region: cents
def cents(amount: object) -> int:
    if type(amount) not in (int, Decimal):
        raise ValueError("amount requires a JSON number in USD dollars")
    amount = Decimal(amount)
    if not amount.is_finite() or amount < 0:
        raise ValueError("amount requires exact nonnegative cents")
    numerator, denominator = amount.as_integer_ratio()
    value, remainder = divmod(numerator * 100, denominator)
    if remainder:
        raise ValueError("amount requires exact nonnegative cents")
    return value
# endregion


def csv_bytes(fields: list[str], rows: list[list]) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(fields)
    writer.writerows(rows)
    return buffer.getvalue().encode()


def normalize(work: Path) -> dict[str, bytes]:
    order = json.loads((work / "order.json").read_bytes(), parse_float=Decimal)
    order_id = text_field(order, "order_id")
    if required(order, "currency") != "USD":
        raise ValueError("expected USD; obtain the source currency contract")
    requested = cents(required(order, "requested"))
    receipts = required(order, "receipts")
    if not isinstance(receipts, list):
        raise ValueError("receipts requires a list")
    rows = []
    for receipt in receipts:
        leg = text_field(receipt, "leg")
        amount = cents(required(receipt, "amount"))
        status = text_field(receipt, "status")
        if status not in {"accepted", "settled"}:
            raise ValueError(f"unknown receipt status: {status}")
        rows.append([order_id, leg, amount, status])

    with (work / "roles.csv").open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ROLE_FIELDS:
            raise ValueError("role file has unexpected columns")
        roles = list(reader)
    for role in roles:
        if set(role) != set(ROLE_FIELDS) or any(not role[k] for k in ROLE_FIELDS):
            raise ValueError("incomplete role record")
        if role["order_id"] != order_id:
            raise ValueError("role names a different order")

    return {
        "orders.csv": csv_bytes(["order_id", "requested_cents", "currency"],
                                [[order_id, requested, "USD"]]),
        "receipts.csv": csv_bytes(["order_id", "leg", "amount_cents", "status"], rows),
        "customers.json": (json.dumps(roles, separators=(",", ":")) + "\n").encode(),
    }


if __name__ == "__main__":
    import sys
    try:
        for name in normalize(Path(__file__).resolve().parent / "work"):
            print(name)
    except (ValueError, OSError) as error:
        sys.exit(f"stopped: {error}")
