"""Expand the school's short register into dated evidence rows.
Book: Chapter 12, section 12.6
Run: python ch12/school.py
"""
import argparse
from pathlib import Path
from claims import correlate
from files import HERE, read


def report(path, time=None):
    data = read(path)
    stamp = lambda t: "2026-11-05T" + t + ":00Z"
    case, query = data["case"], data["query"]
    case["reported_at"] = stamp("07:00")
    if time:
        query["business_at"] = query["cutoff"] = stamp(time)
    common = dict(case_id=case["case_id"], notice="Trip")
    notices = [dict(**common, version=v, issued_at=stamp(t), items=items) for v,t,items in data["rounds"]]
    events = [dict(**common, version=v, item=i, event=e, at=stamp(t), event_id=str(idx))
              for idx,(v,i,e,t) in enumerate(data["events"])]
    for row in correlate(case, notices, events, query):
        print(row["version"], row["item"], row["status"], row["action"], sep=" | ")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path, default=HERE/"school.json")
    p.add_argument("--time")
    args = p.parse_args()
    report(args.file, args.time)
