"""Build Chapter 4 inputs and retain original evidence.
Book: Chapter 3, section 3.4
Run: python ch03/run.py
"""
import argparse
import hashlib
import json
from pathlib import Path
from tables import make_tables, csv_rows

HERE = Path(__file__).resolve().parent
NAMES = ("orders.csv", "receipts.csv", "customers.json")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(source: Path, supplement: Path) -> tuple[dict, list]:
    manifest = (source / "manifest.json").read_bytes()
    hashes = json.loads(manifest)["files"]
    inputs = {}
    for name in NAMES:
        data = (source / name).read_bytes()
        if digest(data) != hashes.get(name):
            raise ValueError(f"input digest mismatch: {name}")
        inputs[name] = data
    tables, roles = make_tables(inputs, supplement.read_bytes())
    for name, data in inputs.items():
        tables["source/" + name] = data
    tables["source/manifest.json"] = manifest
    return tables, roles


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start")
    parser.add_argument("--mapping", type=Path, default=HERE / "start/supplement/customer_map.csv")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    if (args.source.resolve() == args.out.resolve()
            or args.out.resolve().is_relative_to((HERE / "start").resolve())):
        parser.error("choose a separate output directory")
    try:
        tables, roles = build(args.source, args.mapping)
        hashes = {name: digest(data) for name, data in sorted(tables.items())}
        for name, data in tables.items():
            target = args.out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        (args.out / "manifest.json").write_text(
            json.dumps({"files": hashes}, indent=2) + "\n", encoding="utf-8")
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, f"STOP: {error}\n")
    print(f"orders={len(csv_rows(tables['orders.csv']))} receipts={len(csv_rows(tables['receipts.csv']))}")
    for row in roles:
        print(row["role"], row["source"], row["local_id"], row["customer_id"] or "?", row["review"])


if __name__ == "__main__":
    main()
