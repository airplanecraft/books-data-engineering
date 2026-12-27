"""Try a whole-delivery currency change against the same source records.
Book: Chapter 7, section 7.6
Run: python solutions/ch07/hold.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        source, out = Path(tmp)/"source", Path(tmp)/"out"
        subprocess.run([sys.executable, "ch07/practice.py", "currency", "--dest", source], check=True)
        attempt = subprocess.run([sys.executable, "ch07/run.py", "--supplement", source,
                                  "--out", out], capture_output=True, text=True)
        if attempt.returncode == 0 or out.exists() or "currency conflict" not in attempt.stderr:
            raise RuntimeError("expected batch refusal")
        print(attempt.stderr.strip())


if __name__ == "__main__":
    main()
