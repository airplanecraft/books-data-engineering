"""Check a damaged controlled map.
Book: Chapter 23, section 23.3
Run: python solutions/ch23/mapping.py
"""
import hashlib
import sys
import tempfile
from pathlib import Path
from shutil import copytree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch23"))
from tables import HERE, permitted, read, save


def solve():
    with tempfile.TemporaryDirectory() as folder:
        archive = Path(folder) / "old"
        copytree(HERE / "old/archive", archive)
        path = archive / "restricted.json"
        evidence = read(path)
        evidence["lines"].pop(0)
        save(path, evidence)
        try:
            permitted(archive, "v1", {"GA", "GB"})
        except ValueError as error:
            assert str(error) == "incomplete training map"
            payload = (archive / "training.jsonl").read_bytes()
            assert hashlib.sha256(payload).hexdigest() == evidence["sha256"]
            covered = {line for line, group in evidence["lines"]}
            missing = set(range(1, len(payload.splitlines()) + 1)) - covered
            assert missing == {1}
            print(error, "first missing line", min(missing))
            return
        raise AssertionError("incomplete map accepted")


if __name__ == "__main__":
    solve()
