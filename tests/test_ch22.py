"""Exercise both migration entry points and corrupt one validated input.
Book: Chapter 22, section 22.3
Run: python -m unittest discover -s tests -p test_ch22.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MigrationTest(unittest.TestCase):
    def test_switches_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            scratch = Path(tmp)
            out = scratch/"out"
            source = ROOT/"ch22/start"
            inputs = [str(source/"ch14"), str(scratch/"release")]
            shutil.copytree(source/"ch19", inputs[1])
            command = [sys.executable, "ch22/run.py", "--out", str(out)]
            subprocess.run(command, cwd=ROOT, check=True, capture_output=True)
            subprocess.run(command+["--from", *inputs], cwd=ROOT, check=True, capture_output=True)
            subprocess.run([sys.executable,"ch22/check.py","--out",str(out)], cwd=ROOT, check=True)
            log = json.loads((out/"migration.json").read_text())
            self.assertEqual(log[-2]["reason"], "withdrawn passage retained")
            self.assertEqual(log[-1]["active"], "desk-fixed-2d-v1")
            checks = log[-1]["checks"]
            self.assertFalse(any(c["hits"] for c in checks if c["query"] == "internal-allowed"))
            (Path(inputs[1])/"permissions.json").write_text("{}")
            bad = subprocess.run(command+["--from", *inputs], cwd=ROOT, capture_output=True)
            self.assertNotEqual(bad.returncode, 0)

    def test_transfer_exercises(self):
        def run_script(path):
            return subprocess.check_output([sys.executable, path], cwd=ROOT, text=True)
        self.assertEqual(run_script("solutions/ch22/width.py").splitlines(),
                         ["[1, 0] dimension mismatch", "[1, 0, 0] 1.0"])
        self.assertEqual(run_script("solutions/ch22/library.py").splitlines(),
                         ["west []", "east ['loan/v4/p2/0:12']", "east after withdrawal []"])
