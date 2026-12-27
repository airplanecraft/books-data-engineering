"""Build a versioned passage inventory for retrieval.
Book: Chapter 13, section 13.4
Run: python ch13/run.py
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from documents import assemble
from files import HERE, OUT, SUP, UP, manifest, read, verify, write


def build(source, supplement, out):
    for folder in (source, supplement, HERE/"start"):
        if out.resolve().is_relative_to(folder.resolve()) or folder.resolve().is_relative_to(out.resolve()):
            raise ValueError("input and output overlap")
    verify(source, UP, "ch11-v1", "ch10")
    verify(supplement, SUP, "ch13-sample-v1", "supplement")
    docs = read(supplement/"documents.json")
    withdrawals = read(supplement/"withdrawals.json")
    at = read(supplement/"release.json")["at"]
    current, archived, parents = assemble(docs, withdrawals, at, read(source/"revisions.json"))
    fields = ("query_id", "policy_id", "business_at", "cutoff", "contract_key", "reason")
    queries = [{k: q[k] for k in fields} for q in read(source/"answers.json")]
    lineage = dict(as_of=at, withdrawals=withdrawals, inputs=read(source/"manifest.json")["files"],
                   supplement=read(supplement/"manifest.json")["files"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as scratch:
        stage = Path(scratch)/"package"
        stage.mkdir()
        for name, value in (("chunks", current), ("archive", archived), ("sources", parents),
                            ("queries", queries), ("lineage", lineage)):
            write(stage/f"{name}.json", value)
        meta = manifest(stage, OUT, "ch13-v1", "ch11")
        write(stage/"manifest.json", meta)
        if out.exists():
            verify(out, OUT, "ch13-v1", "ch11")
            if meta != read(out/"manifest.json"):
                raise ValueError("choose a new directory for changed evidence")
        else:
            stage.rename(out)
    print(f"current={len(current)} archived={len(archived)} parents={len(parents)} queries={len(queries)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE/"start/upstream")
    parser.add_argument("--supplement", type=Path, default=HERE/"start/supplement")
    parser.add_argument("--out", type=Path, default=HERE/"out")
    args = parser.parse_args()
    build(args.source, args.supplement, args.out)
