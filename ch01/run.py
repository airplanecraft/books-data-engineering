"""Read a refund order and report the amount supported by settlement evidence.
Book: Chapter 1, section 1.3
Run: python ch01/run.py
"""
import argparse
import hashlib
import json
from pathlib import Path

CHAPTER = Path(__file__).resolve().parent
CASES = ("main", "demo", "willow", "harbor")


# region: evidence
def confirmed_amount(order: dict) -> int:
    confirmed = 0
    for receipt in order["receipts"]:
        if receipt["status"] == "settled":
            confirmed += receipt["amount"]
    return confirmed
# endregion


def locations(case: str) -> tuple[Path, Path]:
    if case == "main":
        return CHAPTER / "start/order.json", CHAPTER / "out"
    if case == "demo":
        return CHAPTER / "work/demo/order.json", CHAPTER / "work/demo/out"
    return (CHAPTER / "challenge/start" / f"{case}.json",
            CHAPTER / "challenge/out" / case)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, default="main")
    case = parser.parse_args().case
    source, destination = locations(case)
    if case == "demo" and not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes((CHAPTER / "start/order.json").read_bytes())
    data = source.read_bytes()
    order = json.loads(data)
    confirmed = confirmed_amount(order)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "order.json").write_bytes(data)
    manifest = {"files": {"order.json": hashlib.sha256(data).hexdigest()}}
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"input={source}")
    print(f"order={order['order_id']}")
    print(f"confirmed={confirmed} {order['currency']}")
    print(f"unconfirmed={order['requested'] - confirmed} {order['currency']}")
    print(f"output={destination}")


if __name__ == "__main__":
    main()
