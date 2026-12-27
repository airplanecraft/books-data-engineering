"""Inspect a controlled audit example without opening a live search service.
Book: Chapter 14, section 14.1
Run: python ch14/inspect_query.py
"""
import argparse
from tempfile import TemporaryDirectory
from pathlib import Path
from files import HERE, read
from retrieve import blocked, tokens
from run import build


def inspect(query_id):
    with TemporaryDirectory() as scratch:
        package = Path(scratch)/"out"
        build(HERE/"start/upstream", HERE/"start/supplement", package)
        cases = read(package/"queries.json")
        q = next((r for r in cases if r["query_id"] == query_id), None)
        if q is None:
            raise ValueError("available: " + ", ".join(r["query_id"] for r in cases))
        rows = read(package/"corpus.json")
        revoked = {(r["doc_id"], r["version"]) for r in read(package/"lineage.json")["withdrawals"]}
        print(f'{q["query_id"]} | {q["role"]} | {q["question"]}')
        for row in rows:
            if row["kind"] == q["kind"]:
                score = len(tokens(q["question"]) & tokens(row["text"]))
                print(f'{row["chunk_id"]} | overlap={score} | {blocked(row, q, revoked) or "eligible"}')
        r = next(r for r in read(package/"results.json") if r["query_id"] == query_id)
        for name in ("lexical", "vector"):
            print(name + ": " + (", ".join(r[name]) or "(empty)"))
        for hit in r["hits"]:
            print(f'{hit["chunk_id"]} | {hit["text"]}')
        if r["reason"]:
            print("REFUSE | " + r["reason"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", default="faq-current")
    inspect(parser.parse_args().query)
