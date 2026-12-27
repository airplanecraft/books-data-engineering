"""Compare a candidate to the frozen text at two cutoffs.
Book: Chapter 17, section 17.2
Run: python solutions/ch17/boundary.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch17"))
from files import HERE, read
from screening import overlap

rows = {r["turn_id"]: r for r in read(HERE / "start/ch16/candidates.json")}
for pair in read(HERE / "start/supplement/decisions.json"):
    a, b = pair["candidate"], pair["reference"]
    q, r = [overlap(rows[a][k], rows[b][k]) for k in ("prompt", "completion")]
    score = max(q, r)
    print(a, b, f"question={q:.2f} answer={r:.2f} maximum={score:.2f}",
          "flag at .60:", score >= .60, "flag at .20:", score >= .20)
    print("The recorded decision takes precedence:", pair["decision"], pair["reason"])
