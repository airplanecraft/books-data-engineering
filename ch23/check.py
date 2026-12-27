"""Pack and independently replay the handoff.
Book: Chapter 23, section 23.4
Run: python ch23/check.py
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from tables import HERE, digest, read, save


def members(root):
    fixed = ["run.py", "tables.py", "check.py", "requirements.txt", "README.md"]
    return sorted(fixed + [p.relative_to(root).as_posix()
                           for group in ("inputs", "events", "old", "evidence")
                           for p in (root / group).rglob("*") if p.is_file()])


def verify(root):
    hashes = read(root / "manifest.json")
    if set(hashes) != set(members(root)):
        raise ValueError("handoff inventory differs")
    for name, expected in hashes.items():
        if digest((root / name).read_bytes()) != expected:
            raise ValueError(f"handoff mismatch: {name}")


def replay(root, stage="all"):
    # Isolate interpreter paths and reject Python socket operations in the runner.
    bootstrap = """import sys, runpy
def offline(event, args):
    if event.startswith('socket.'):
        raise RuntimeError('offline rehearsal')
sys.addaudithook(offline)
sys.path.insert(0, '.')
sys.argv = ['run.py', '--stage', sys.argv[1]]
runpy.run_path('run.py', run_name='__main__')
"""
    return subprocess.run([sys.executable, "-I", "-c", bootstrap, stage], cwd=root,
                          text=True, capture_output=True, env={**os.environ, "PYTHONPATH": ""})


def handoff(root, output):
    verify(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as packet:
        for name in [*members(root), "manifest.json"]:
            packet.write(root / name, "ch23/" + name)
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        with zipfile.ZipFile(output) as packet:
            packet.extractall(temp / "sender")
        sender = temp / "sender/ch23"
        verify(sender)
        recipient = temp / "reader/ch23"
        recipient.parent.mkdir()
        shutil.copytree(sender, recipient)
        sender.rename(temp / "removed-sender")
        (recipient / "evidence").rename(temp / "sealed-answers")
        repair = recipient / "inputs/repair/TER-5.json"
        repair.rename(temp / "sealed-page")
        failure = replay(recipient)
        if not failure.returncode or "TER-5.json" not in failure.stderr:
            raise ValueError("missing supplement escaped intake")
        if (recipient / "work/release.duckdb").exists():
            raise ValueError("negative case wrote a database")
        print("missing supplement: stopped before database write")
        (temp / "sealed-page").rename(repair)
        success = replay(recipient)
        if success.returncode:
            raise ValueError(success.stderr)
        expected = read(temp / "sealed-answers/decisions.json")
        actual = read(recipient / "work/accepted.json")
        if set(actual) != set(expected):
            raise ValueError("missing or extra delivery")
        for key in expected:
            if actual[key] != expected[key]:
                raise ValueError(f"receiver mismatch: {key}")
        print("independent replay: four deliveries match every field")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", type=Path, default=HERE / "work/handoff.zip")
    args = parser.parse_args()
    try:
        handoff(HERE, args.zip)
    except (ValueError, OSError) as error:
        parser.exit(1, f"STOP: {error}\n")
