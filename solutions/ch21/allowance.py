"""Compare one desk correction under two allowances.
Book: Chapter 21, section 21.5
Run: python solutions/ch21/allowance.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch21"))
from files import HERE, read
from replay import replay

events = read(HERE / "start/upstream/changes.json") + read(HERE / "start/supplement/continuation.json")
short, first = replay(events, 2)
long, second = replay(events, 5)
for entry in (first[5], second[5]):
    print(entry["frontier"], entry["action"])
print("same windows:", short == long)
