"""Recheck the allowed travel question after its source is withdrawn.
Book: Chapter 14, section 14.6
Run: python solutions/ch14/withdrawal.py
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"ch14"))
from files import HERE, read
from retrieve import retrieve
from run import build


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        out = Path(temp)/"out"
        build(HERE/"start/upstream", HERE/"start/supplement", out)
        q = next(q for q in read(out/"queries.json") if q["query_id"] == "travel-paraphrase")
        rows = read(out/"corpus.json")
        revoked = {(r["doc_id"], r["version"]) for r in read(out/"lineage.json")["withdrawals"]}
        for state in (revoked, revoked | {("travel-terms", 1)}):
            result = retrieve(rows, q, state)
            print([hit["chunk_id"] for hit in result["hits"]], result["reason"])
