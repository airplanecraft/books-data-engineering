"""Build the internal desk fact package from dated answers and claim events.
Book: Chapter 12, section 12.3
Run: python ch12/run.py
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from claims import correlate
from files import HERE, OUT, UP, SUP, read, write, manifest, verify


def build(source, extra, out):
    for path in (source, extra, HERE / "start"):
        if path.resolve().is_relative_to(out.resolve()) or out.resolve().is_relative_to(path.resolve()):
            raise ValueError("input and output overlap")
    verify(source, UP, "ch11-v1", "ch10")
    verify(extra, SUP, "ch12-sample-v1", "supplement")
    answers = read(source / "answers.json")
    case = read(extra / "case.json")
    query, = [q for q in answers if q["query_id"] == case["query_id"]]
    items = correlate(case, read(extra / "notices.json"), read(extra / "events.json"), query)
    facts = [dict(kind="business_answer", **q) for q in answers] + items
    lineage = dict(purpose="internal desk reconciliation", role="claims-desk", customer_export=False,
                   parent="desk-104/ch11-v1", rule="ch12-v1", inputs=read(source/"manifest.json")["files"],
                   supplement=read(extra/"manifest.json")["files"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)/"new"
        stage.mkdir()
        write(stage/"facts.json", facts)
        write(stage/"lineage.json", lineage)
        meta = manifest(stage, OUT, "ch12-v1", "ch11")
        write(stage/"manifest.json", meta)
        if out.exists():
            verify(out, OUT, "ch12-v1", "ch11")
            if read(out/"manifest.json") != meta:
                raise ValueError("choose a fresh output directory")
        else:
            stage.rename(out)
    for r in items:
        print(r["item"], r["status"], r["last_verified_at"], r["action"], sep=" | ")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="source", type=Path, default=HERE/"start/upstream")
    p.add_argument("--supplement", type=Path, default=HERE/"start/supplement")
    p.add_argument("--out", type=Path, default=HERE/"out")
    args = p.parse_args()
    build(args.source, args.supplement, args.out)
