"""Verify the inventory and resolve every passage against its parent.
Book: Chapter 13, section 13.4
Run: python ch13/check.py
"""
import argparse
from pathlib import Path
from documents import passages
from files import HERE, OUT, read, verify


def check(folder):
    verify(folder, OUT, "ch13-v1", "ch11")
    lineage = read(folder/"lineage.json")
    blocked = {(r["doc_id"], r["version"]) for r in lineage["withdrawals"]}
    expected = {"archive": [], "chunks": []}
    parents = set()
    for doc in read(folder/"sources.json"):
        parent = doc["doc_id"], doc["version"]
        if parent in parents or parent in blocked:
            raise ValueError("invalid source parent")
        parents.add(parent)
        at = lineage["as_of"]
        if max(doc["valid_from"], doc["known_at"]) > at:
            raise ValueError("future parent")
        expired = doc["valid_to"] is not None and doc["valid_to"] <= at
        if expired and not doc["archive_allowed"]:
            raise ValueError("retention denied")
        for span in passages(doc):
            start, end = span["start"], span["end"]
            if doc["text"][start:end] != span["text"]:
                raise ValueError("incorrect span")
            meta = {k: doc[k] for k in ("doc_id", "version", "kind", "roles", "contract_key",
                                        "valid_from", "valid_to", "known_at")}
            identifier = f"{parent[0]}/v{parent[1]}/p{span['page']}/{start}:{end}"
            expected["archive" if expired else "chunks"].append(dict(chunk_id=identifier, **meta, **span))
    for name, rows in expected.items():
        if rows != read(folder/f"{name}.json"):
            raise ValueError("passage inventory differs from parent")
    print(f"verified {sum(map(len, expected.values()))} spans across {len(parents)} parents")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE/"out")
    check(parser.parse_args().out)
