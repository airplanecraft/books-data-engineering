"""Decide each expense claim while retaining the source export.
Book: Chapter 2, section 2.4
Run: python solutions/ch02/reimburse.py
"""
import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def decide(row: dict) -> dict:
    amount = row["amount"]
    if type(amount) not in (int, Decimal) or not Decimal(amount).is_finite() or amount < 0:
        raise ValueError("invalid amount")
    currency = row["currency"]
    if currency not in {"EUR", "USD"}:
        raise ValueError("unsupported currency; request the currency contract")
    if row.get("unit") is None:
        raise ValueError("missing unit; request the original amount unit")
    if row["unit"] not in {"cents", "dollars"}:
        raise ValueError("unsupported unit; request its scale")
    if row["unit"] == "dollars" and currency != "USD":
        raise ValueError("dollars requires USD")
    numerator, denominator = amount.as_integer_ratio()
    scale = 100 if row["unit"] == "dollars" else 1
    minor, remainder = divmod(numerator * scale, denominator)
    if remainder:
        raise ValueError("fractional cents")
    raw = row.get("received_at")
    utc = None
    if raw is not None:
        instant = datetime.fromisoformat(raw)
        if instant.utcoffset() is None:
            raise ValueError("missing UTC offset; request the offset for this receipt")
        utc = instant.astimezone(timezone.utc).isoformat()
    return {"amount_cents": minor, "currency": currency, "received_utc": utc}


if __name__ == "__main__":
    rows = json.loads((ROOT / "ch02/challenge/reimbursements.json").read_bytes(),
                      parse_float=Decimal)
    for row in rows:
        try:
            result = decide(row)
        except ValueError as error:
            result = {"hold": str(error)}
        print(json.dumps({"source": row, "decision": result}, default=str))
