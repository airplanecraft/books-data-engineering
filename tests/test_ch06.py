"""Exercise an isolated capture, refusal, retry, deletion and independent checks.
Book: Chapter 6, section 6.4
Run: python -m unittest discover -s tests -p test_ch06.py
"""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


class CaptureTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.chapter = self.root / "ch06"
        shutil.copytree(ROOT / "ch06", self.chapter,
                        ignore=shutil.ignore_patterns("out", "work", "__pycache__"))

    def command(self, script: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(self.chapter / script), *args],
                              text=True, capture_output=True)

    def test_seal_and_verify(self) -> None:
        self.assertEqual(self.command("run.py").returncode, 0)
        self.assertEqual(self.command("run.py").returncode, 0)
        self.assertEqual(self.command("check.py").returncode, 0)
        out = self.chapter / "out"
        self.assertEqual(len(json.loads((out / "events.json").read_bytes())), 3)
        self.assertIn("4000,settled", (out / "receipts.csv").read_text())
        (out / "events.json").write_text("[]")
        self.assertIn("output differs", self.command("check.py").stderr)
        self.assertIn("existing output differs", self.command("run.py").stderr)

    def test_rejected_inputs(self) -> None:
        for case, message in [("gap", "expected position 102"), ("drift", "source version changed")]:
            result = self.command("run.py", "--feed", str(self.chapter / "challenge" / case))
            self.assertIn(message, result.stderr)
            self.assertFalse((self.chapter / "out").exists())
        (self.chapter / "work/supplement/page-2.json").unlink()
        self.assertIn("page-2.json", self.command("run.py").stderr)

    def test_retry_deletion_and_reference(self) -> None:
        for case, count in [("retry", 2), ("delete", 1)]:
            out = self.root / case
            result = self.command("run.py", "--feed", str(self.chapter / "challenge" / case),
                                  "--out", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"events=3 receipts={count}", result.stdout)
            self.assertEqual(self.command("check.py", "--out", str(out)).returncode, 0)
            paths = {"retry": "solutions/ch06/retry.py", "delete": "solutions/ch06/delete.py"}
            answer = subprocess.check_output([sys.executable, ROOT / paths[case]], text=True)
            self.assertIn("identical repeat True" if case == "retry" else "B 4000 remove", answer)

    def test_feed_contract_edges(self) -> None:
        import hashlib
        feed = self.chapter / "challenge/retry"
        for name, change, message in [
            ("page-1.json", lambda p: p["events"][0].update(position=102), "expected position 101"),
            ("page-2.json", lambda p: p["events"][0].update(photo_id="P-X"), "conflicting repeat"),
            ("page-2.json", lambda p: p.update(after=None), "broken continuation"),
            ("page-3.json", lambda p: p.update(next=["more", 104]), "invalid next cursor"),
            ("snapshot.json", lambda p: p.update(feed_end=104), "incomplete feed"),
        ]:
            with self.subTest(message=message):
                local = self.root / message
                shutil.copytree(feed, local)
                target = local / name
                value = json.loads(target.read_bytes())
                change(value)
                target.write_text(json.dumps(value))
                manifest = json.loads((local / "manifest.json").read_bytes())
                manifest["files"][name] = hashlib.sha256(target.read_bytes()).hexdigest()
                (local / "manifest.json").write_text(json.dumps(manifest))
                self.assertIn(message, self.command("run.py", "--feed", str(local)).stderr)
                self.assertFalse((self.chapter / "out").exists())
