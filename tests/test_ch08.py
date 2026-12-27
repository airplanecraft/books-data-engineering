"""Check chapter 8 handoff integrity, historical boundaries and exercises.
Book: Chapter 8, section 8.6
Run: python -m unittest discover -s tests -p test_ch08.py
"""
import unittest
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(script, *args, ok=True):
    return subprocess.run([sys.executable, str(ROOT / script), *map(str, args)],
                          capture_output=True, text=True, check=ok)


class HistoryTests(unittest.TestCase):
    def test_history(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tmp_path = Path(tmp.name)
        out = tmp_path / "out"
        run("ch08/run.py", "--out", out)
        run("ch08/check.py", "--out", out)
        history = out / "history.json"
        for when, result in [("2026-08-31T00:00:00Z", "no recorded term"),
                             ("2026-10-31T23:59:59Z", "HOME-1"),
                             ("2026-11-01T00:00:00Z", "HOME-2")]:
            assert result in run("ch08/lookup.py", "--file", history, "--when", when).stdout
        rows = json.loads(history.read_text())
        for end, problem in [("2026-10-31T23:59:59Z", "gap"), ("2026-11-01T00:00:01Z", "overlap")]:
            rows[1]["valid_to"] = end
            history.write_text(json.dumps(rows))
            assert problem in run("ch08/lookup.py", "--file", history, ok=False).stderr
        assert run("ch08/check.py", "--out", out, ok=False).returncode


    def test_missing_file_even_if_manifest_omits_it(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tmp_path = Path(tmp.name)
        source = tmp_path / "source"
        shutil.copytree(ROOT / "ch08/start", source)
        (source / "rejected.json").unlink()
        m = json.loads((source / "manifest.json").read_text())
        for key in ("files", "rows"):
            del m[key]["rejected.json"]
        (source / "manifest.json").write_text(json.dumps(m))
        assert run("ch08/run.py", "--from", source, "--out", tmp_path / "out", ok=False).returncode


    def test_store_transfer(self):
        assert "'North': 500" in run("solutions/ch08/districts.py").stdout
        result = run("solutions/ch08/transfer.py").stdout
        for expected in ["gap S-02: 0 assignments", "overlap S-01: 2 assignments", "'North': 1000"]:
            assert expected in result
