"""Compare outputs with the working inputs and manifest.
Book: Chapter 2, section 2.2
Run: python ch02/check.py
"""
import json
import sys

from run import HERE, digest, normalize


def check() -> None:
    expected = normalize(HERE / "work")
    out = HERE / "out"
    for name, data in expected.items():
        if (out / name).read_bytes() != data:
            raise ValueError(f"differs from working input: {name}")
    if json.loads((out / "manifest.json").read_bytes()) != {
        "files": {name: digest(data) for name, data in expected.items()}
    }:
        raise ValueError("manifest differs")
    print("checked 3 files against work and manifest")


if __name__ == "__main__":
    try:
        check()
    except (ValueError, OSError, ArithmeticError) as error:
        sys.exit(f"stopped: {error}")
