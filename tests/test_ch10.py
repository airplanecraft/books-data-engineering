"""Exercise the chapter entry points against fresh local directories.
Book: Chapter 10, section 10.4
Run: python -m unittest discover -s tests -p test_ch10.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CH = Path(__file__).resolve().parents[1]/"ch10"


class Handoff(unittest.TestCase):
    def test_views_and_withdrawal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def invoke(script, *args, success=True):
                result = subprocess.run([sys.executable, CH/script, *args], capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, success, result.stderr)
            out = root/"baseline"
            invoke("run.py", "--out", out)
            invoke("check.py", "--out", out)
            views = json.loads((out/"views.json").read_text())
            self.assertEqual(views["customer/self-service"], [{"order_id":"TR-104","role":"policyholder"}])
            self.assertNotIn("quality/training", views)
            self.assertEqual({r["subject"] for r in views["agent/case-work"]}, {"person-A","person-B","person-C"})
            self.assertEqual(views["quality/review"][0].keys(), {"role"})
            dates = json.loads((out/"asof.json").read_text())
            self.assertEqual(len(dates["refunds"]), 3)
            extra, changed = root/"transfer", root/"changed"
            invoke("practice.py", "--dest", extra)
            invoke("run.py", "--supplement", extra, "--out", changed)
            invoke("check.py", "--out", changed)
            self.assertNotIn("agent/case-work", json.loads((changed/"views.json").read_text()))
            copies = json.loads((changed/"copies.json").read_text())
            self.assertEqual(copies[-1]["disposition"], "unresolved")
            for script, folder, expected in [
                ("solutions/ch10/receipt.py", out, "arrived_at 2026-11-05T10:05:00Z"),
                ("solutions/ch10/transfer.py", changed, "former-agent-cache unresolved"),
            ]:
                report = subprocess.check_output([sys.executable, CH.parent/script, folder], text=True)
                self.assertIn(expected, report)
            (extra/"copies.json").unlink()
            invoke("run.py", "--supplement", extra, "--out", root/"fail", success=False)
            self.assertFalse((root/"fail").exists())
            shutil.copy(out/"views.json", out/"unexpected.json")
            invoke("check.py", "--out", out, success=False)
