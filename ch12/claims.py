"""Match desk evidence to a specific request for a document.
Book: Chapter 12, section 12.3
Run: python ch12/run.py
"""
NEXT = {"requested": "uploaded", "uploaded": "received", "received": "approved"}
ACTION = {"requested": "ask for upload", "uploaded": "confirm receipt",
          "received": "await review", "approved": "none"}


def correlate(case, notices, events, query):
    if case["query_id"] != query["query_id"] or case["policy_id"] != query["policy_id"]:
        raise ValueError("case and query disagree")
    if query["status"] != "verified" or not query["contract_key"]:
        raise ValueError("contract unavailable")
    limit = min(query["business_at"], query["cutoff"])
    if case["reported_at"] > limit:
        raise ValueError("case report unavailable")
    eligible = [n for n in notices if n["case_id"] == case["case_id"] and n["issued_at"] <= limit]
    current = {}
    for n in sorted(eligible, key=lambda n: n["version"]):
        if n["notice"] in current and current[n["notice"]]["version"] == n["version"]:
            raise ValueError("duplicate notice version")
        current[n["notice"]] = n
    facts = []
    for notice, n in sorted(current.items()):
        for item in n["items"]:
            key = (case["case_id"], notice, n["version"], item)
            matches = [e for e in events if (e["case_id"], e["notice"], e["version"], e["item"]) == key
                       and n["issued_at"] <= e["at"] <= limit]
            state, last, ids = "requested", n["issued_at"], []
            for e in sorted(matches, key=lambda row: (row["at"], row["event_id"])):
                if e["event"] != NEXT.get(state):
                    raise ValueError(f"unproved transition for {key}")
                state, last = e["event"], e["at"]
                ids.append(e["event_id"])
            facts.append(dict(kind="claim_item", **case, notice=notice, version=n["version"],
                              item=item, issued_at=n["issued_at"], status=state, last_verified_at=last,
                              action=ACTION[state], event_ids=ids, contract_key=query["contract_key"],
                              business_at=query["business_at"], cutoff=query["cutoff"]))
    return facts
