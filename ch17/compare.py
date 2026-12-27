"""Inspect pair scores and review decisions inside the desk.
Book: Chapter 17, section 17.2
Run: python ch17/compare.py
"""
from files import HERE, read
from screening import overlap

if __name__ == "__main__":
    rows = {r["turn_id"]: r for r in read(HERE / "start/ch16/candidates.json")}
    for pair in read(HERE / "start/supplement/decisions.json"):
        a, b = (rows[pair[k]] for k in ("candidate", "reference"))
        scores = [overlap(a[k], b[k]) for k in ("prompt", "completion")]
        print(a["turn_id"], b["turn_id"], *(f"{v:.2f}" for v in scores), pair["decision"])
