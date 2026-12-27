"""Test fixed-package handoff, failed checkpoints and partition repair.
Book: Chapter 18, section 18.4
Run: python -m unittest discover -s tests -p test_ch18.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Orchestration(unittest.TestCase):
    def invoke(self, script, *args, success=True):
        result = subprocess.run([sys.executable, ROOT / script, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout + result.stderr

    def test_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            self.invoke("ch18/run.py", "--out", out)
            first = (out / "manifest.json").read_bytes()
            self.invoke("ch18/run.py", "--from", ROOT / "ch18/start/upstream", "--out", out, "--failures", "1")
            self.assertEqual(first, (out / "manifest.json").read_bytes())
            self.assertIn("positions=3", self.invoke("ch18/check.py", "--out", out))
            up = Path(tmp) / "up"
            shutil.copytree(ROOT / "ch18/start/upstream", up)
            (up / "operations.json").unlink()
            self.invoke("ch18/run.py", "--from", up, "--out", out, success=False)

    def test_recovery(self):
        log = self.invoke("solutions/ch18/resume.py")
        self.assertIn("last durable task: capture", log)
        self.assertIn("resumed: package", log)

    def test_repair(self):
        log = self.invoke("solutions/ch18/week.py")
        self.assertIn("2026-11-05 changed total=7", log)
        self.assertEqual(log.count("unchanged"), 6)
        self.assertIn("input version differs", log)
