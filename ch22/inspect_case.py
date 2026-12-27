"""Inspect one fixed query and its fallback citation.
Book: Chapter 22, section 22.1
Run: python ch22/inspect_case.py
"""
from search import OLD, encode, similarity
from storage import HERE, read

if __name__ == "__main__":
    source = HERE/"start/ch14"
    samples = read(HERE/"start/supplement/samples.json")
    row = next(r for r in read(source/"corpus.json") if r["text"] == "USD 790.00")
    q = next(r for r in read(source/"queries.json") if r["query_id"] == "premium-now")
    for model in (OLD, "desk-2b", "desk-3c"):
        print(model, "passage", encode(row, model, samples), "query", encode(q, model, samples))
    try:
        similarity(row, "desk-2b", encode(q, "desk-2b", samples))
    except ValueError as error:
        print("mixed comparison refused:", error)
