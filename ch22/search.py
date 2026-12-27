"""Encode fixed texts and search an index under current authority.
Book: Chapter 22, section 22.2
Run: python ch22/run.py
"""
from math import hypot

OLD = "desk-fixed-2d-v1"
WIDTH = {OLD: 2, "desk-2b": 2, "desk-3c": 3}


# region: encode
def encode(record, model, samples):
    if model == OLD:
        return record["vector"]
    text = record.get("text", record.get("question"))
    return samples[model][text]
# endregion


def withdrawn(row, policy):
    return {"doc_id": row["doc_id"], "version": row["version"]} in policy["withdrawals"]


def build_index(corpus, model, samples, policy):
    return [dict(row, encoder=model, vector=encode(row, model, samples))
            for row in corpus if not withdrawn(row, policy)]


# region: compare
def similarity(row, model, query_vector):
    if row["encoder"] != model:
        raise ValueError("encoder mismatch")
    vector = row["vector"]
    if len(vector) != WIDTH[model] or len(query_vector) != WIDTH[model]:
        raise ValueError("dimension mismatch")
    dot = sum(a*b for a, b in zip(vector, query_vector))
    return dot / (hypot(*vector) * hypot(*query_vector))
# endregion


def query(index, q, model, samples, policy, store):
    if store not in policy["roles"]["corpus"]:
        return []
    vector = encode(q, model, samples)
    scores = []
    for row in index:
        if withdrawn(row, policy) or q["role"] not in row["roles"] or row["kind"] != q["kind"]:
            continue
        if row["kind"] == "contract" and row["contract_key"] != q["contract_key"]:
            continue
        if row["known_at"] > q["cutoff"] or row["valid_from"] > q["business_at"]:
            continue
        if row["valid_to"] and row["valid_to"] <= q["business_at"]:
            continue
        score = similarity(row, model, vector)
        if score > 0:
            scores.append((-score, row["chunk_id"]))
    return [key for _, key in sorted(scores)[:q["k"]]]
