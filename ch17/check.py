"""Verify the training file against its mapping and current grants.
Book: Chapter 17, section 17.4
Run: python ch17/check.py
"""
import argparse
import json
from pathlib import Path
from files import HERE, OUT, digest, read, verify
from screening import instant


def check(folder):
    verify(folder, OUT, "ch17-v1", "ch16+training-desk")
    data = (folder / "train.jsonl").read_bytes()
    mapping = read(folder / "lineage.json")
    grants = read(folder / "permissions.json")
    rows = data.splitlines()
    if (mapping["train_sha256"] != digest(data) or mapping["version"] != "train-" + digest(data)
            or len(mapping["rows"]) != len(rows) or grants["as_of"] != mapping["as_of"]):
        raise ValueError("file and mapping disagree")
    clock = instant(grants["as_of"])
    for number, (line, link) in enumerate(zip(rows, mapping["rows"]), 1):
        row = json.loads(line)
        if (set(row) != {"prompt", "completion"} or link["line"] != number
                or not all(isinstance(v, str) and v.strip() for v in row.values())):
            raise ValueError("invalid training line")
        grant = grants["groups"][link["group_key"]]
        if (grant["purpose"] != "supervised-training" or instant(grant["granted_at"]) > clock
                or grant["revoked_at"] and instant(grant["revoked_at"]) <= clock):
            raise ValueError("inactive training permission")
    print(f"verified {len(rows)} line mappings and current grants")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE / "out")
    check(parser.parse_args().out)
