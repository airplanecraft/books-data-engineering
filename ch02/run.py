"""Normalize the insurance refund export.
Book: Chapter 2, section 2.1
Run: python ch02/run.py
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from convert import normalize

HERE = Path(__file__).resolve().parent


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run(source: Path | None = None) -> None:
    work = HERE / "work"
    if source:
        payload = (source / "order.json").read_bytes()
        declared = json.loads((source / "manifest.json").read_bytes())
        if declared != {"files": {"order.json": digest(payload)}}:
            raise ValueError("order.json differs from the chapter 1 manifest")
    else:
        payload = (HERE / "start/order.json").read_bytes()
    work.mkdir(exist_ok=True)
    working_order = work / "order.json"
    if source and working_order.exists() and working_order.read_bytes() != payload:
        raise ValueError("work/order.json differs; keep a copy and rename work before import")
    if not working_order.exists():
        working_order.write_bytes(payload)
    if not (work / "roles.csv").exists():
        (work / "roles.csv").write_bytes((HERE / "start/supplement/roles.csv").read_bytes())
    files = normalize(work)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name, data in files.items():
        (out / name).write_bytes(data)
    manifest = {"files": {name: digest(data) for name, data in files.items()}}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote orders.csv, receipts.csv, customers.json")
    print(files["receipts.csv"].decode(), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path)
    try:
        run(parser.parse_args().source)
    except (ValueError, OSError, ArithmeticError, csv.Error) as error:
        parser.exit(1, f"stopped: {error}\n")
