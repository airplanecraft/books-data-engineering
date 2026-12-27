"""Build the fact and historical policy tables from verified records.
Book: Chapter 8, section 8.2
Run: python ch08/run.py
"""
import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from files import HERE, descriptor, read, upstream_names, verify, write
from history import derive


def build(source, out):
    names = upstream_names()
    verify(source, names, "ch07-v1", ["ch05", "ch06", "supplement"])
    tables = derive(read(source / "accepted.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.resolve().is_relative_to(source.resolve()) or source.resolve().is_relative_to(out.resolve()):
        raise ValueError("input and output overlap")
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "delivery"
        shutil.copytree(source, stage)
        (stage / "manifest.json").rename(stage / "source-manifest.json")
        for name, rows in tables.items():
            write(stage / name, rows)
        names |= tables.keys() | {"source-manifest.json"}
        write(stage / "manifest.json", descriptor(stage, names, "ch08-v1", "ch07"))
        if out.exists():
            verify(out, names, "ch08-v1", "ch07")
            out.rename(Path(tmp) / "old")
        stage.rename(out)
    print(f"facts={len(tables['facts.json'])} policy_versions={len(tables['history.json'])}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    build(args.source, args.out)
