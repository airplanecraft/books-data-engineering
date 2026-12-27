"""Select citable passages and combine two deterministic rankings.
Book: Chapter 14, section 14.1
Run: python ch14/run.py
"""
import math
import re


# region: cosine
def cosine(left, right):
    if not left or len(left) != len(right):
        raise ValueError("incompatible vector dimensions")
    denominator = math.hypot(*left) * math.hypot(*right)
    if not denominator:
        raise ValueError("zero vector has no direction")
    return sum(a * b for a, b in zip(left, right)) / denominator
# endregion


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


# region: gates
def blocked(row, q, withdrawn):
    if (row["doc_id"], row["version"]) in withdrawn:
        return "withdrawn source"
    if q["role"] not in row["roles"]:
        return "role denied"
    if row["kind"] != q["kind"]:
        return "wrong source class"
    if row["kind"] == "contract" and row["contract_key"] != q["contract_key"]:
        return "wrong contract revision"
    if row["known_at"] > q["cutoff"]:
        return "source not yet known"
    if row["valid_from"] > q["business_at"] or (
        row["valid_to"] and q["business_at"] >= row["valid_to"]
    ):
        return "outside effective interval"
    return None
# endregion


# region: fusion
def fuse(rankings):
    scores = {}
    for ranking in rankings:
        for rank, key in enumerate(ranking, 1):
            scores[key] = scores.get(key, 0) + 1 / rank
    return sorted(scores, key=lambda key: (-scores[key], key))
# endregion


def retrieve(rows, q, withdrawn):
    allowed = [row for row in rows if not blocked(row, q, withdrawn)]
    by_id = {row["chunk_id"]: row for row in allowed}
    lexical, vector = {}, {}
    for key, row in by_id.items():
        overlap = len(tokens(q["question"]) & tokens(row["text"]))
        if overlap:
            lexical[key] = overlap
        score = cosine(q["vector"], row["vector"])
        if score > 0:
            vector[key] = score
    ranks = [sorted(scores, key=lambda key: (-scores[key], key)) for scores in (lexical, vector)]
    ids = fuse(ranks)[:q["k"]]
    reason = None
    if not ids:
        if q["kind"] == "contract" and not q["contract_key"]:
            reason = q["resolution"] or "missing contract"
        elif any(row["kind"] == q["kind"] and q["role"] not in row["roles"] for row in rows):
            reason = "no authorized evidence"
        else:
            reason = "no matching eligible source"
    fields = ("chunk_id", "doc_id", "version", "page", "start", "end", "text")
    hits = [{field: by_id[key][field] for field in fields} for key in ids]
    return dict(query_id=q["query_id"], lexical=ranks[0], vector=ranks[1], hits=hits, reason=reason)
