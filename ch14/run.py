"""Build the controlled retrieval corpus and replay the fixed questions.
Book: Chapter 14, section 14.4
Run: python ch14/run.py
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from files import HERE, OUT, SUP, UP, manifest, read, verify, write
from retrieve import retrieve


def metrics(cases, results):
    permitted = hits = lexical_hits = forbidden = correct_refusals = 0
    for q, r in zip(cases, results, strict=True):
        top = {h["chunk_id"] for h in r["hits"]}
        forbidden += len(top & set(q["forbidden"]))
        if q["should_refuse"]:
            correct_refusals += bool(r["reason"]) and not top
        else:
            permitted += 1
            hits += bool(top & set(q["expected"]))
            lexical_hits += bool(set(r["lexical"][:q["k"]]) & set(q["expected"]))
    return dict(permitted=permitted, hybrid_hits=hits, lexical_hits=lexical_hits,
                forbidden_appearances=forbidden, refusals=correct_refusals, k=1)


def build(source, supplement, out):
    for folder in (source, supplement, HERE/"start"):
        if out.resolve().is_relative_to(folder.resolve()) or folder.resolve().is_relative_to(out.resolve()):
            raise ValueError("input and output overlap")
    verify(source, UP, "ch13-v1", "ch11")
    verify(supplement, SUP, "ch14-sample-v1", "supplement")
    lineage = read(source/"lineage.json")
    withdrawn = {(r["doc_id"], r["version"]) for r in lineage["withdrawals"]}
    parents = {(r["doc_id"], r["version"]): r for r in read(source/"sources.json")}
    vectors = read(supplement/"vectors.json")
    rows = []
    for row in read(source/"chunks.json") + read(source/"archive.json"):
        key = (row["doc_id"], row["version"])
        if key in withdrawn:
            continue
        if parents[key]["text"][row["start"]:row["end"]] != row["text"]:
            raise ValueError("source span mismatch")
        rows.append(dict(row, vector=vectors[row["chunk_id"]], encoder="desk-fixed-2d-v1"))
    context = {r["query_id"]: r for r in read(source/"queries.json")}
    cases = []
    for sample in read(supplement/"cases.json"):
        base = context[sample["context"]]
        cases.append(base | sample | {"resolution": base["reason"]})
    results = [retrieve(rows, q, withdrawn) for q in cases]
    report = metrics(cases, results)
    lineage = dict(lineage, inputs=read(source/"manifest.json")["files"],
                   supplement=read(supplement/"manifest.json")["files"])
    values = dict(corpus=rows, queries=cases, results=results, metrics=report, lineage=lineage)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as scratch:
        stage = Path(scratch)/"package"
        stage.mkdir()
        for name, value in values.items():
            write(stage/f"{name}.json", value)
        meta = manifest(stage, OUT, "ch14-v1", "ch13")
        write(stage/"manifest.json", meta)
        if out.exists():
            verify(out, OUT, "ch14-v1", "ch13")
            if read(out/"manifest.json") != meta:
                raise ValueError("choose a fresh output for changed inputs")
        else:
            stage.rename(out)
    print(" ".join(f"{key}={value}" for key, value in report.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE/"start/upstream")
    parser.add_argument("--supplement", type=Path, default=HERE/"start/supplement")
    parser.add_argument("--out", type=Path, default=HERE/"out")
    args = parser.parse_args()
    build(args.source, args.supplement, args.out)
