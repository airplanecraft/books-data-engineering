"""Check both independent appointment lookups in either order.
Book: Chapter 16, section 16.6
Run: python solutions/ch16/paths.py
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"ch16"))
from files import HERE, read
from rules import example, inspect

case = read(HERE/"appointment.json")
for path in case["allowed_paths"]:
    reasons = inspect(case,dict(example(case),path=path))
    print(" + ".join(path),"|",", ".join(reasons) or "pass")
