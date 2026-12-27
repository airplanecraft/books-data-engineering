"""Resolve dates, revisions, and evidence at a given cutoff.
Book: Chapter 11, section 11.2
Run: python ch11/run.py
"""
def revisions(data, registry, amendments):
    rows = []
    for h in data["history"]:
        receipt = registry[h["version_key"]]
        rows.append(dict(h, valid_to=receipt["original_end"], known_at=receipt["known_at"],
                         revision=1, premium_cents=receipt["premium_cents"]))
    for amendment in amendments:
        base = next(r for r in rows if r["version_key"] == amendment["version_key"])
        rows.append(dict(base, **amendment))
    for row in rows:
        row["contract_key"] = f'{row["version_key"]}/r{row["revision"]}'
    return rows


def contract(rows, query):
    # region: choose
    day, cutoff = query["business_at"], query["cutoff"]
    eligible = [r for r in rows if r["policy_id"] == query["policy_id"]
                and r["known_at"] <= cutoff and r["valid_from"] <= day]
    if not eligible:
        return None, "missing contract"
    start = max(r["valid_from"] for r in eligible)
    same_start = [r for r in eligible if r["valid_from"] == start]
    highest = max(r["revision"] for r in same_start)
    winners = [r for r in same_start if r["revision"] == highest]
    if len(winners) != 1:
        return None, "conflicting contract"
    row = winners[0]
    if row["valid_to"] and day >= row["valid_to"]:
        return None, "expired contract"
    return row, None
    # endregion


def refund(data, order_id, query):
    latest = {}
    # region: refund
    for event in data["refunds"]:
        when = event["effective_at"] or event["known_at"]
        if event["order_id"] != order_id or when > query["business_at"]:
            continue
        if event["known_at"] > query["cutoff"]:
            continue
        latest.setdefault(event["leg"], []).append(event)
    total = 0
    events = []
    for leg in sorted(latest):
        candidates = latest[leg]
        rev = max(e["rev"] for e in candidates)
        top = [e for e in candidates if e["rev"] == rev]
        if len(top) != 1:
            return None, [], "conflicting receipt"
        receipt = top[0]
        events.append(receipt["event_id"])
        if receipt["status"] == "settled":
            total += receipt["amount_cents"]
    return (total, events, None) if events else (None, [], "missing receipt")
    # endregion


def answer(data, rows, ledger, q):
    row, reason = contract(rows, q)
    result = dict(q, contract_key=None, revision=None, premium_cents=None, settled_cents=None,
                  payment_status=None, renewal_status=None, receipt_ids=[], reason=reason, status="withheld")
    if reason:
        return result
    result.update(contract_key=row["contract_key"], revision=row["revision"], premium_cents=row["premium_cents"])
    for event in ledger:
        if (event["policy_id"] == q["policy_id"] and event["effective_at"] <= q["business_at"]
                and event["known_at"] <= q["cutoff"]):
            result[event["kind"] + "_status"] = event["status"]
    if "order_id" in q:
        payments = [p for p in data["payments"] if p["policy_id"] == q["policy_id"] and p["order_id"] == q["order_id"]]
        dated = {e["source_id"] for e in ledger if e["kind"] == "payment" and e["policy_id"] == q["policy_id"]
                 and e["effective_at"] <= q["business_at"] and e["known_at"] <= q["cutoff"]}
        matched = [p for p in payments if p["id"] in dated]
        if len(matched) == 1:
            result["payment_id"] = matched[0]["id"]
            result["paid_cents"] = matched[0]["amount_cents"]
        else:
            result["payment_status"] = None
        order = next((o for o in data["orders"] if o["order_id"] == q["order_id"]), None)
        linked = any(a.get("order_id") == q["order_id"] and a["policy_id"] == q["policy_id"]
                     for a in data["applications"])
        if order is None or not linked:
            result["reason"] = "missing order link"
            return result
        total, ids, error = refund(data, q["order_id"], q)
        result.update(settled_cents=total, receipt_ids=ids, requested_cents=order["requested_cents"],
                      currency=order["currency"])
        if error or total != order["requested_cents"]:
            result["reason"] = error or "full refund unverified"
            return result
    result["status"] = "verified"
    return result
