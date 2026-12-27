"""Replay the buffered meter packets and report changed windows.
Book: Chapter 21, section 21.5
Run: python solutions/ch21/device.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch21"))
from files import HERE, read
from replay import replay

windows, journal = replay(read(HERE / "start/supplement/device.json"))
for entry in journal[2:]:
    print(entry["position"], entry["start"], entry["action"], entry["before"], entry["after"])
for window in windows:
    print(window["start"], window["rows"])
