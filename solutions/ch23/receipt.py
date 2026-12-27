"""Investigate a conflicting receipt in a copy.
Book: Chapter 23, section 23.2
Run: python solutions/ch23/receipt.py
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch23"))
from run import HERE, main, read, save
from shutil import copytree


def solve():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name in ("inputs", "events"):
            copytree(HERE / name, root / name)
        path = root / "inputs/initial/batch.json"
        source = read(path)
        source["receipts"][2]["cents"] = 3200
        save(path, source)
        try:
            main(root, root / "work", "all")
        except ValueError as error:
            row = source["receipts"][2]
            assert str(error) == "conflicting receipt " + row["id"]
            print(error, "order", row["order"])
            assert not (root / "work/release.duckdb").exists()
            return
        raise AssertionError("conflict accepted")


if __name__ == "__main__":
    solve()
