"""Check the transfer cards and verify the original handoff.
Book: Chapter 1, section 1.4
Run: python solutions/ch01/cards.py
"""
import json
from pathlib import Path
import subprocess
import sys

chapter = Path(__file__).resolve().parents[2] / "ch01"
subprocess.run([sys.executable, chapter / "run.py"], check=True)
for case in ("harbor", "willow", "willow", "harbor"):
    subprocess.run([sys.executable, chapter / "run.py", "--case", case], check=True)
    source = chapter / "challenge/start" / f"{case}.json"
    order = json.loads(source.read_bytes())
    for receipt in order["receipts"]:
        print(f"{order['order_id']} leg {receipt['leg']}: "
              f"{receipt['status']} {receipt['amount']} {order['currency']}")
print("TR-308's payment notice concerns another order and a payment into a policy.")
subprocess.run([sys.executable, chapter / "check.py"], check=True)
