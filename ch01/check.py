"""Check that the selected handoff matches its input and saved fingerprint.
Book: Chapter 1, section 1.4
Run: python ch01/check.py
"""
import argparse
import hashlib
import json
from run import CASES, locations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, default="main")
    case = parser.parse_args().case
    source, destination = locations(case)
    try:
        original = source.read_bytes()
        saved = (destination / "order.json").read_bytes()
        manifest = json.loads((destination / "manifest.json").read_bytes())
        digest = hashlib.sha256(saved).hexdigest()
        if original != saved or digest != manifest["files"]["order.json"]:
            raise ValueError("input, copy and manifest disagree")
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(f"check failed ({case}): {error}") from error
    print(f"verified={case} order={json.loads(saved)['order_id']}")


if __name__ == "__main__":
    main()
