"""Exercise the offline stream and its two policy variations.
Book: Chapter 21, section 21.5
Run: python -m unittest discover -s tests -p test_ch21.py
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def call(script, *args, check=True):
    return subprocess.run([sys.executable, ROOT / script, *args], cwd=ROOT, check=check,
                          capture_output=True, text=True)


class StreamTest(unittest.TestCase):
    def test_rebuild_and_digest(self):
        with tempfile.TemporaryDirectory() as folder:
            args = ("--out", folder)
            first = call("ch21/run.py", *args).stdout
            self.assertEqual(call("ch21/run.py", *args).stdout, first)
            self.assertIn("revise 4 -> 5", first)
            p = Path(folder) / "windows.json"
            self.assertEqual([r["rows"] for r in json.loads(p.read_text())], [5, 5, 2])
            self.assertIn("verified 3 windows", call("ch21/check.py", *args).stdout)
            p.write_bytes(p.read_bytes() + b" ")
            self.assertNotEqual(call("ch21/check.py", *args, check=False).returncode, 0)

    def test_variations(self):
        self.assertIn("10:18:00Z accumulate", call("solutions/ch21/allowance.py").stdout)
        device = call("solutions/ch21/device.py").stdout
        self.assertIn("revise 4 7", device)
        self.assertIn("accumulate 1 3", device)
