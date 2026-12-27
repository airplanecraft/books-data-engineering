"""Settle the second demo leg and check the edited order.
Book: Chapter 1, section 1.4
Run: python solutions/ch01/settle.py
"""
import json
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile

chapter = Path(__file__).resolve().parents[2] / "ch01"
with tempfile.TemporaryDirectory() as folder:
    chapter = shutil.copytree(chapter, Path(folder) / "ch01",
                              ignore=shutil.ignore_patterns("out", "work", "__pycache__"))
    subprocess.run([sys.executable, chapter / "run.py"], check=True)
    print("Prediction: confirmed=100 USD, unconfirmed=0 USD", flush=True)
    order = json.loads((chapter / "start/order.json").read_bytes())
    order["receipts"][1]["status"] = "settled"
    demo = chapter / "work/demo/order.json"
    demo.parent.mkdir(parents=True, exist_ok=True)
    demo.write_text(json.dumps(order, indent=2) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, chapter / "run.py", "--case", "demo"], check=True)
    subprocess.run([sys.executable, chapter / "check.py"], check=True)
    main_order = json.loads((chapter / "out/order.json").read_bytes())
    status = next(row["status"] for row in main_order["receipts"] if row["leg"] == "B")
    if status != "accepted":
        raise ValueError("original leg B changed")
    print(f"main leg B={status}")
