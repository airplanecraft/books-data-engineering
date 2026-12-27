"""Rename a working field, reproduce the rejection, then repair and check.
Book: Chapter 2, section 2.1
Run: python solutions/ch02/rename.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def demonstrate() -> None:
    with tempfile.TemporaryDirectory() as folder:
        chapter = Path(folder) / "ch02"
        shutil.copytree(ROOT / "ch02", chapter,
                        ignore=shutil.ignore_patterns("work", "out", "__pycache__"))
        command = [sys.executable, "run.py"]
        subprocess.run(command, cwd=chapter, capture_output=True, check=True)
        path = chapter / "work/order.json"
        original = path.read_bytes()
        order = json.loads(original)
        order["requested_amount"] = order.pop("requested")
        path.write_text(json.dumps(order), encoding="utf-8")
        failed = subprocess.run(command, cwd=chapter, text=True, capture_output=True)
        if failed.returncode == 0 or "missing field: requested" not in failed.stderr:
            raise RuntimeError("expected rejection for missing requested")
        print(failed.stderr.strip())
        path.write_bytes(original)
        subprocess.run(command, cwd=chapter, capture_output=True, check=True)
        print((chapter / "out/orders.csv").read_text().strip())
        checked = subprocess.check_output([sys.executable, "check.py"], cwd=chapter, text=True)
        print(checked.strip())


if __name__ == "__main__":
    demonstrate()
