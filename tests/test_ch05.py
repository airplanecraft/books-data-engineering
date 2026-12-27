"""Rebuild from the upstream package alone and exercise alternate scans.
Book: Chapter 5, section 5.4
Run: python -m unittest discover -s tests -p test_ch05.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Layout(unittest.TestCase):
    def test_independent_package(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(ROOT / "ch05", root / "ch05",
                            ignore=shutil.ignore_patterns("out", "work", "__pycache__"))
            shutil.copytree(ROOT / "ch05/start", root / "ch04/out",
                            ignore=shutil.ignore_patterns("supplement"))
            shutil.copytree(ROOT / "solutions/ch05", root / "solutions/ch05")

            def run(*args: str) -> str:
                return subprocess.check_output([sys.executable, *args], cwd=root, text=True)

            run("ch05/run.py", "--from", "ch04/out")
            self.assertIn("verified files=20", run("ch05/check.py"))
            manifest = (root / "ch05/out/manifest.json").read_bytes()
            run("ch05/run.py")
            self.assertEqual(manifest, (root / "ch05/out/manifest.json").read_bytes())
            self.assertEqual(20, len(json.loads(manifest)["files"]))
            self.assertIn("Scanning Files: 1/2", run("ch05/query.py", "--explain"))
            self.assertIn("R1 | 12", run("ch05/query.py", "--sql", "solutions/ch05/march.sql"))
            query = ["ch05/query.py", "--sql", "solutions/ch05/station.sql"]
            self.assertEqual(["R1 | 12", "R2 | 15"], run(*query).splitlines()[1:])
            self.assertNotIn("File Filters", run(*query, "--explain"))
            (root / "ch04/out/source/orders.csv").write_text("broken")
            rejected = subprocess.run([sys.executable, "ch05/run.py", "--from", "ch04/out"],
                                      cwd=root, text=True, capture_output=True)
            self.assertNotEqual(0, rejected.returncode)
            self.assertIn("digest mismatch", rejected.stderr)
            self.assertEqual(manifest, (root / "ch05/out/manifest.json").read_bytes())
