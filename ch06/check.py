"""Verify every file and reproduce the sealed results from the enclosed evidence.
Book: Chapter 6, section 6.4
Run: python ch06/check.py
"""
import argparse
import json
from pathlib import Path
from run import HERE, build


def check(out: Path) -> None:
    data, manifest = build(out / "source", out / "supplement")
    if json.loads((out / "manifest.json").read_bytes()) != manifest:
        raise ValueError("manifest differs from replay")
    names = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    if names != set(data) | {"manifest.json"}:
        raise ValueError("unexpected output file list")
    for name, raw in data.items():
        if (out / name).read_bytes() != raw:
            raise ValueError(f"output differs: {name}")
    print(f"verified files={len(data)} end_position={manifest['end_position']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    try:
        check(parser.parse_args().out)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        parser.exit(1, f"STOP: {error}\n")
