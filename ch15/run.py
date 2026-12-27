"""Package observed dialogue and dated reviews in separate registers.
Book: Chapter 15, section 15.3
Run: python ch15/run.py
"""
import argparse
from pathlib import Path

from desk import rebuild
from files import FACT, HERE, OUT, SEARCH, SUP, manifest, read, verify, write


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate " + key)
    return result


def build(parents, out):
    facts, search = parents
    sup = HERE / "start/supplement"
    verify(facts, FACT, "ch12-v1", "ch11")
    verify(search, SEARCH, "ch14-v1", "ch13")
    verify(sup, SUP, "ch15-supplement-v1", "synthetic-desk")
    tables = (indexed([r for r in read(facts/"facts.json") if r["kind"] == "business_answer"], "query_id"),
              indexed(read(search/"queries.json"), "query_id"), indexed(read(search/"results.json"), "query_id"),
              indexed(read(search/"corpus.json"), "chunk_id"))
    tickets = indexed(read(sup/"tickets.json"), "ticket_id")
    dialogue = read(sup/"dialogue.json")
    by_turn = indexed(dialogue, "turn_id")
    events, features, cards = rebuild(dialogue, tickets, tables)
    ledger = read(sup/"outcomes.json")
    outcomes = indexed(ledger["reviews"], "turn_id")
    access = indexed(read(sup/"access.json"), "ticket_id")
    clock = ledger["as_of"]
    reviews, groups = [], []
    for row, card in zip(features, cards):
        tid, turn = row["ticket_id"], row["turn_id"]
        label = outcomes[turn]
        mature = label["observed_at"] <= clock
        reviews.append(dict(turn_id=turn, mature=mature, observed_at=label["observed_at"] if mature else None,
                            disposition=label["disposition"] if mature else "pending",
                            reference=label["reference"] if mature else None,
                            complaint=label["complaint"] if mature else None,
                            correction=label["correction"] if mature else None))
        perm = access[tid]
        groups.append(dict(turn_id=turn, **tickets[tid], **{k:v for k,v in perm.items() if k != "ticket_id"}))
        if row["tool"]["error"]:
            confirmed = by_turn[turn]["handoff_confirmed_at"]
            card["next_step"] = "ask about handoff"
            if confirmed and confirmed <= row["prediction_time"]:
                card["next_step"] = "attach draft to open ticket"
                card["handoff"] = dict(ticket_id=tid, status="draft", confirmed_at=confirmed,
                                       reason=row["tool"]["error"], evidence_ids=row["tool"]["evidence_ids"])
    lineage = dict(role="quality-desk", customer_export=False, as_of=clock,
                   parents={p:read(d/"manifest.json")["files"] for p,d in
                            [("ch12",facts),("ch14",search),("supplement",sup)]})
    out.mkdir(parents=True, exist_ok=True)
    for name, value in zip(("events","features","review","groups","cards","lineage"),
                           (events,features,reviews,groups,cards,lineage)):
        write(out/(name+".json"), value)
    write(out/"manifest.json", manifest(out, OUT, "ch15-v1", "ch12+ch14"))
    print(f"turns={len(features)} events={len(events)} mature={sum(r['mature'] for r in reviews)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="parents", nargs=2, type=Path, default=[HERE/"start/ch12", HERE/"start/ch14"])
    parser.add_argument("--out", type=Path, default=HERE/"out")
    args = parser.parse_args()
    build(args.parents,args.out)
