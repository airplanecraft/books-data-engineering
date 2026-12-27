"""Assemble reproducible two-clock answers for the desk.
Book: Chapter 11, section 11.3
Run: python ch11/run.py
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from evidence import answer, revisions
from files import HERE, OUT, SUP, UP, manifest, read, verify, write


def build(source, extra, out):
    for path in (source, extra, HERE / "start"):
        if path.resolve().is_relative_to(out.resolve()) or out.resolve().is_relative_to(path.resolve()):
            raise ValueError("input and output overlap")
    verify(source, UP, "ch10-v1", "ch09")
    verify(extra, SUP, "ch11-sample-v1", "supplement")
    data = read(source / "asof.json")
    rows = revisions(data, read(extra / "registry.json"), read(extra / "amendments.json"))
    ledger = read(extra / "ledger.json")
    queries = read(extra / "queries.json")
    answers = [answer(data, rows, ledger, q) for q in queries]
    lineage = dict(purpose="dated-evidence", parent="desk-104/ch10-v1", rule="ch11-v1",
                   inputs=read(source/"manifest.json")["files"], supplement=read(extra/"manifest.json")["files"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)/"new"
        stage.mkdir()
        for name, value in [("revisions.json", rows), ("answers.json", answers), ("lineage.json", lineage)]:
            write(stage/name, value)
        meta = manifest(stage, OUT, "ch11-v1", "ch10")
        write(stage/"manifest.json", meta)
        if out.exists():
            verify(out, OUT, "ch11-v1", "ch10")
            if read(out/"manifest.json") != meta:
                raise ValueError("use a new output directory for changed evidence")
        else:
            stage.rename(out)
    for r in answers:
        print(r["query_id"], r["contract_key"], r["premium_cents"], r["settled_cents"], r["reason"] or r["status"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="source", type=Path, default=HERE/"start/upstream")
    p.add_argument("--supplement", type=Path, default=HERE/"start/supplement")
    p.add_argument("--out", type=Path, default=HERE/"out")
    a = p.parse_args()
    build(a.source, a.supplement, a.out)
