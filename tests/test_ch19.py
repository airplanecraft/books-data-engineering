"""Test release intake, recovery and a second withdrawal.
Book: Chapter 19, section 19.6
Run: python -m unittest discover -s tests -p test_ch19.py
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Release(unittest.TestCase):
    def invoke(self, script, *args, success=True):
        result = subprocess.run([sys.executable, script, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout + result.stderr

    def test_practice(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp) / "ch19"
            shutil.copytree(ROOT / "ch19", base, ignore=shutil.ignore_patterns("work","out","__pycache__"))
            script = base / "practice.py"
            self.assertIn("interrupted after eval", self.invoke(script, "--after", "3"))
            for turn in ("F505.1", "F503.1"):
                log = self.invoke(script, "--withdraw", turn, "--clock", "2026-11-05T10:17:00Z",
                                  success=turn == "F505.1")
                self.assertIn("active r3" if turn == "F505.1" else "turn absent from r2", log)

    def test_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp) / "ch19"
            shutil.copytree(ROOT / "ch19", base, ignore=shutil.ignore_patterns("work","out","__pycache__"))
            paths = [base / "start" / f"ch{n}" for n in (12,14,16,17,18)]
            self.invoke(base / "run.py")
            manifest = (base / "out/manifest.json").read_bytes()
            self.invoke(base / "run.py", "--from", *paths)
            self.assertEqual(manifest, (base / "out/manifest.json").read_bytes())
            self.invoke(base / "check.py")
            lineage = paths[3] / "lineage.json"
            data = json.loads(lineage.read_text())
            data["rows"][0]["group_key"] = data["rows"][1]["group_key"]
            lineage.write_text(json.dumps(data))
            file = paths[3] / "manifest.json"
            receipt = json.loads(file.read_text())
            receipt["files"]["lineage.json"] = hashlib.sha256(lineage.read_bytes()).hexdigest()
            file.write_text(json.dumps(receipt))
            result = self.invoke(base / "run.py", "--from", *paths, success=False)
            self.assertIn("line 1 group", result)
            self.assertEqual(manifest, (base / "out/manifest.json").read_bytes())

    def test_interruption(self):
        result = self.invoke(ROOT / "solutions/ch19/interruption.py")
        self.assertIn("interrupted after eval", result)
        self.assertIn("after_rollback [0, 0, 0, 0]", result)
        self.assertIn("fresh_reader [10, 9, 9, 2]", result)

    def test_remaining_group(self):
        result = self.invoke(ROOT / "solutions/ch19/second_group.py")
        self.assertIn("eligible training rows 0", result)
        self.assertIn("denied F505.1", result)
        self.assertIn("active r3", result)
