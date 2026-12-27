"""Check evidence preservation, refusal, repair, and input validation.
Book: Chapter 7, section 7.4
Run: python -m unittest discover -s tests -p test_ch07.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, success=True):
    attempt = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    if (attempt.returncode == 0) != success:
        raise AssertionError(attempt.stderr or attempt.stdout)
    return attempt.stdout + attempt.stderr


class Gate(unittest.TestCase):
    def test_repair(self):
        with tempfile.TemporaryDirectory() as tmp:
            base, extra, fixed = [Path(tmp)/n for n in ("base", "extra", "fixed")]
            run("ch07/run.py", "--out", base)
            run("ch07/check.py", "--out", base)
            run("ch07/practice.py", "repair", "--dest", extra)
            run("ch07/run.py", "--supplement", extra, "--out", fixed)
            run("ch07/check.py", "--out", fixed)
            self.assertIn("unchanged=9 changed=0", run("solutions/ch07/compare.py", base, fixed))
            self.assertEqual(json.loads((fixed/"rejected.json").read_text()), [])
            (base/"accepted.json").write_text("[]")
            self.assertIn("digest differs", run("ch07/check.py", "--out", base, success=False))

    def test_refusal(self):
        self.assertIn("currency conflict", run("solutions/ch07/hold.py"))
        with tempfile.TemporaryDirectory() as tmp:
            extra, out = Path(tmp)/"stale", Path(tmp)/"out"
            run("ch07/practice.py", "stale", "--dest", extra)
            self.assertIn("freshness window", run("ch07/run.py", "--supplement", extra,
                                                  "--out", out, success=False))
            self.assertFalse(out.exists())

    def test_missing_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            six = Path(tmp)/"six"
            shutil.copytree(ROOT/"ch07/start/ch06", six)
            (six/"events.json").unlink()
            self.assertIn("missing events.json", run("ch07/run.py", "--from",
                ROOT/"ch07/start/ch05", six, "--out", Path(tmp)/"out", success=False))
