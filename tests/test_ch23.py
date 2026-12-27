"""Exercise the capstone with a fresh receiver.
Book: Chapter 23, section 23.4
Run: python -m unittest discover -s tests -p test_ch23.py
"""
import tempfile
import unittest
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def call(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout


class HandoffTests(unittest.TestCase):
    def test_handoff(self):
        with tempfile.TemporaryDirectory() as folder:
            output = call("ch23/check.py", "--zip", str(Path(folder) / "handoff.zip"))
            self.assertIn("match every field", output)

    def test_receipt_conflict(self):
        self.assertIn("conflicting receipt R8A", call("solutions/ch23/receipt.py"))

    def test_missing_line(self):
        self.assertIn("incomplete training map", call("solutions/ch23/mapping.py"))

    def test_contract_and_audience(self):
        from ch23.tables import HERE, build, inspect_batch, read
        batch = read(HERE / "inputs/initial/batch.json")
        page = read(HERE / "inputs/repair/TER-5.json")
        events = read(HERE / "events/timeline.json")
        for changes in ({"id": "TER-X"}, {"contract": "C5"}, {"audience": "staff"}):
            with self.subTest(changes=changes):
                pages = batch["pages"] + [dict(page, **changes)]
                self.assertEqual(inspect_batch(batch, pages), ["TER-5"])
        batch["tickets"][0]["page"] = "OPS-1"
        with self.assertRaisesRegex(ValueError, "outside the public packet"):
            build(batch, batch["pages"] + [page], {"GB"}, events[3])

    def test_archive_refusals_precede_writes(self):
        import shutil
        import duckdb
        from ch23.tables import HERE, install, read, save
        for defect in ("missing", "digest", "version", "grant"):
            with self.subTest(defect=defect), tempfile.TemporaryDirectory() as folder:
                archive = Path(folder) / "archive"
                shutil.copytree(HERE / "old/archive", archive)
                mapping = archive / "restricted.json"
                if defect == "missing":
                    mapping.unlink()
                if defect == "version":
                    save(mapping, dict(read(mapping), version="other"))
                if defect == "digest":
                    with (archive / "training.jsonl").open("ab") as stream:
                        stream.write(b"\n")
                with duckdb.connect() as db:
                    with self.assertRaises((OSError, ValueError)):
                        install(db, archive, "v1", {"GB"})
                    self.assertEqual(db.execute("SHOW TABLES").fetchall(), [])
