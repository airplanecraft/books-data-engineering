"""Check the internal desk package against time and audience boundaries.
Book: Chapter 15, section 15.4
Run: python ch15/check.py
"""
import argparse
from pathlib import Path

from files import HERE, OUT, read, verify


def check(out):
    verify(out, OUT, "ch15-v1", "ch12+ch14")
    features, reviews, groups, cards = [read(out/(key+".json")) for key in ("features","review","groups","cards")]
    events = read(out/"events.json")
    ids = [r["turn_id"] for r in features]
    if len(ids) != len(set(ids)) or any([r["turn_id"] for r in rows] != ids for rows in (reviews,groups,cards)):
        raise ValueError("unaligned turn registers")
    if len(events) != len(ids)*3:
        raise ValueError("event count")
    clock = read(out/"lineage.json")["as_of"]
    for i, (row, review, group, card) in enumerate(zip(features,reviews,groups,cards)):
        event = events[3*i:3*i+3]
        if [x["kind"] for x in event] != ["question","tool","reply"] or any(x["turn_id"]!=ids[i] for x in event):
            raise ValueError("event ordering")
        if set(row) != {"turn_id","ticket_id","prediction_time","role","question","history","tool"}:
            raise ValueError("unexpected feature")
        if row["tool"]["returned_at"] > row["prediction_time"] or row["tool"] != event[1]["body"]:
            raise ValueError("tool outside turn")
        if group["role"] != card["audience"] or card["evidence"] != row["tool"]["result"]:
            raise ValueError("audience or card evidence differs")
        if review["mature"] != bool(review["observed_at"] and review["observed_at"] <= clock):
            raise ValueError("review time mismatch")
        if not review["mature"] and (review["reference"] or review["disposition"] != "pending"):
            raise ValueError("premature review")
    print(f"verified turns={len(ids)} tickets={len(set(r['ticket_id'] for r in groups))} clock={clock}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    check(parser.parse_args().out)
