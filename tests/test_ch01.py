"""Check the chapter handoffs and independently run both worked solutions.
Book: Chapter 1, section 1.4
Run: python -m unittest discover -s tests -p test_ch01.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RefundTest(unittest.TestCase):
    def test_handoffs(self) -> None:
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            for path in ("ch01", "solutions/ch01"):
                shutil.copytree(root / path, copy / path,
                                ignore=shutil.ignore_patterns("out", "work", "__pycache__"))

            def run(*arguments: str) -> str:
                return subprocess.check_output([sys.executable, *arguments],
                                               cwd=copy, text=True)
            self.assertIn("confirmed=60 USD\nunconfirmed=40 USD", run("ch01/run.py"))
            baseline = (copy / "ch01/out/manifest.json").read_bytes()
            demo = run("solutions/ch01/settle.py")
            self.assertIn("confirmed=100 USD\nunconfirmed=0 USD", demo)
            self.assertIn("Prediction: confirmed=100 USD, unconfirmed=0 USD", demo)
            self.assertIn("main leg B=accepted", demo)
            self.assertFalse((copy / "ch01/work/demo").exists())
            cards = run("solutions/ch01/cards.py")
            self.assertIn("order=TR-731\nconfirmed=35 USD\nunconfirmed=15 USD", cards)
            self.assertIn("order=TR-308\nconfirmed=40 USD\nunconfirmed=0 USD", cards)
            self.assertEqual(baseline, (copy / "ch01/out/manifest.json").read_bytes())
            self.assertEqual((copy / "ch01/start/order.json").read_bytes(),
                             (copy / "ch01/out/order.json").read_bytes())
            (copy / "ch01/out/order.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(subprocess.CalledProcessError):
                run("ch01/check.py")
