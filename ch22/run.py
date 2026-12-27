"""Rebuild three isolated generations and rehearse a guarded rollback.
Book: Chapter 22, section 22.3
Run: python ch22/run.py
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from replay import simulate
from storage import HERE, OUTPUT, manifest, read, verify, write


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", nargs=2, type=Path, dest="sources",
                        default=[HERE/"start/ch14", HERE/"start/ch19"])
    parser.add_argument("--out", type=Path, default=HERE/"out")
    args = parser.parse_args()
    out = args.out.resolve()
    for src in [*args.sources, HERE/"start"]:
        if out.is_relative_to(src.resolve()) or src.resolve().is_relative_to(out):
            raise ValueError("overlapping input and output")
    indexes, log = simulate(*args.sources, HERE/"start/supplement")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp)/"package"
        stage.mkdir()
        write(stage/"indexes.json", indexes)
        write(stage/"migration.json", log)
        meta = manifest(stage, OUTPUT, "ch22-v1", "ch14+19")
        write(stage/"manifest.json", meta)
        if out.exists():
            verify(out, OUTPUT, "ch22-v1", "ch14+19")
            if read(out/"manifest.json") != meta:
                raise ValueError("use a fresh output")
        else:
            stage.rename(out)
    for event in log:
        print(event["action"], event["active"], event.get("reason", f'{len(event.get("checks", []))} checks'))


if __name__ == "__main__":
    main()
