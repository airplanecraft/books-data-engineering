"""Replay a read-only lookup using the permissions of one service ticket.
Book: Chapter 15, section 15.2
Run: python ch15/inspect_turn.py
"""


def lookup(turn, ticket, facts, queries, results, chunks):
    key, at = turn["lookup"], turn["answered_at"]
    request = {"lookup": key, "role": ticket["role"], "ticket_id": ticket["ticket_id"]}
    value, refs, error = {}, [], None
    if key in facts:
        fact = facts[key]
        if ticket["group_id"] != {"P-104": "travel-104", "P-H201": "home-201"}.get(fact["policy_id"]):
            error = "policy outside ticket scope"
        elif fact["cutoff"] > at or fact["business_at"] > at:
            error = "evidence arrived later"
        else:
            fields = ("settled_cents", "currency") if fact.get("order_id") else ("premium_cents", "revision")
            value = {k: fact[k] for k in fields}
            refs = fact["receipt_ids"] or [fact["contract_key"]]
            error = fact["reason"]
    else:
        query, result = queries[key], results[key]
        if query["role"] != ticket["role"] or query["cutoff"] > at:
            error = "query outside role or cutoff"
        else:
            allowed_contract = {"travel-104": "P-104/TRAVEL-1/r1"}.get(ticket["group_id"])
            for hit in result["hits"]:
                chunk = chunks[hit["chunk_id"]]
                if (ticket["role"] not in chunk["roles"] or chunk["known_at"] > at
                        or (chunk["contract_key"] and chunk["contract_key"] != allowed_contract)):
                    raise ValueError("ineligible retrieval result")
                refs.append(chunk["chunk_id"])
            value = {"passages": [chunks[ref]["text"] for ref in refs]}
            error = result["reason"]
    return dict(operation="read", requested_at=at, returned_at=at, request=request,
                result=value, evidence_ids=refs, error=error)


def rebuild(dialogue, tickets, tables):
    events, features, cards, history = [], [], [], {}
    for turn in sorted(dialogue, key=lambda row: (row["ticket_id"], row["sequence"])):
        ticket = tickets[turn["ticket_id"]]
        prior = history.setdefault(ticket["ticket_id"], [])
        if turn["sequence"] != len(prior) + 1 or turn["asked_at"] > turn["answered_at"]:
            raise ValueError("invalid turn ordering")
        if prior and prior[-1]["at"] > turn["asked_at"]:
            raise ValueError("overlapping turns")
        tool = lookup(turn, ticket, *tables)
        common = {k: turn[k] for k in ("turn_id", "ticket_id")}
        for kind, at, body in [("question", turn["asked_at"], turn["question"]),
                               ("tool", tool["returned_at"], tool),
                               ("reply", turn["answered_at"], turn["reply"])]:
            events.append(dict(**common, kind=kind, at=at, body=body))
        features.append(dict(**common, prediction_time=turn["answered_at"], role=ticket["role"],
                             question=turn["question"], history=list(prior), tool=tool))
        prior.append(dict(question=turn["question"], reply=turn["reply"], at=turn["answered_at"]))
        cards.append(dict(**common, audience=ticket["role"], evidence=tool["result"],
                          limitation=tool["error"], action="append evidence to open ticket"))
    return events, features, cards
