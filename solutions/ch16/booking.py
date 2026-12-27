"""Audit a scheduling request with a later roster and attempted reservation.
Book: Chapter 16, section 16.6
Run: python solutions/ch16/booking.py
"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"ch16"))
from files import HERE, read
from rules import example, inspect

case = read(HERE/"appointment.json")
proposal = example(case)
proposal["evidence"] = [dict(row) for row in proposal["evidence"]]
proposal["evidence"][1]["available_at"] = "2026-11-05T10:02:00Z"
for path in (["read:joint"], ["read:joint","write:booking"]):
    print(" + ".join(path),"|",", ".join(inspect(case,dict(proposal,path=path))))
