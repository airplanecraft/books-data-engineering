"""Measure a doubled inventory and a scarce-space decision.
Book: Chapter 20, section 20.3
Run: python solutions/ch20/double.py
"""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
with TemporaryDirectory() as tmp:
    out = ["--out", tmp]
    for command in (["run.py", "--copies", "2"], ["check.py"],
                    ["capacity.py", "--volume-bytes", "23", "--deadline-ms", "25"],
                    ["capacity.py", "--volume-bytes", "30", "--deadline-ms", "25"]):
        subprocess.run([sys.executable, str(root/"ch20"/command[0]), *command[1:], *out], check=True)
    metrics = json.loads((root / "ch20/work/measurements.json").read_text())
    for route in ("full", "incremental"):
        print(route, metrics[route]["elapsed_ns"], "ns")
