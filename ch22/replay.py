"""Replay the same judgments on candidate and fallback generations.
Book: Chapter 22, section 22.3
Run: python ch22/run.py
"""
from search import OLD, WIDTH, build_index, query, withdrawn
from storage import UP14, UP19, read, verify


def audit(index, model, queries, samples, policy, source):
    if any(withdrawn(row, policy) for row in index):
        raise ValueError("withdrawn passage retained")
    for row in index:
        original = source[row["chunk_id"]]
        if any(row[k] != original[k] for k in original if k not in ("vector", "encoder")):
            raise ValueError("source citation changed")
    log = []
    for q in queries:
        expected = [k for k in q["expected"] if not withdrawn(source[k], policy)]
        for store in ("old-store", "new-store"):
            hits = query(index, q, model, samples, policy, store)
            allowed = expected if store in policy["roles"]["corpus"] else []
            if hits != allowed or set(hits).intersection(q["forbidden"]):
                raise ValueError(f"unexpected hits for {q['query_id']}")
            log.append(dict(query=q["query_id"], store=store, hits=hits))
    return log


def simulate(up14, up19, supplement):
    verify(up14, UP14, "ch14-v1", "ch13")
    verify(up19, UP19, "ch19-v1", "ch12+14+16+17+18")
    verify(supplement, ["samples.json"], "ch22-sample-v1", "supplement")
    corpus = read(up14/"corpus.json")
    if corpus != read(up19/"exports/r2/corpus.json"):
        raise ValueError("released corpus mismatch")
    samples = read(supplement/"samples.json")
    queries = read(up14/"queries.json")
    policy = read(up19/"permissions.json")
    source = {row["chunk_id"]: row for row in corpus}
    indexes, log = {}, []
    active = OLD
    for model in WIDTH:
        index = build_index(corpus, model, samples, policy)
        checks = audit(index, model, queries, samples, policy, source)
        indexes[model] = index
        log.append(dict(action="activate", previous=active, active=model, checks=checks))
        active = model
    # A later desk exercise withdraws one previously eligible passage.
    later = dict(policy, withdrawals=policy["withdrawals"] + [dict(doc_id="desk-manual", version=1)])
    try:
        audit(indexes[OLD], OLD, queries, samples, later, source)
    except ValueError as error:
        log.append(dict(action="refuse fallback", active=active, reason=str(error)))
    else:
        raise ValueError("stale fallback passed")
    # Purge all retained local generations before retrying the pointer switch.
    for model in WIDTH:
        indexes[model] = build_index(corpus, model, samples, later)
    checks = audit(indexes[OLD], OLD, queries, samples, later, source)
    log.append(dict(action="fallback", previous=active, active=OLD, checks=checks))
    return indexes, log
