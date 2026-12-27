"""Check release evidence against the independent fixed source.
Book: Chapter 20, section 20.3
Run: python ch20/check.py
"""
import argparse
from pathlib import Path
from files import HERE, read, scenario, verify


def check(root):
    verify(root, {"summary.json", "alerts.json"}, "ch20-v1")
    summary = read(root / "summary.json")
    values = summary["values"]
    baseline = {r["key"]:r["rows"] for r in read(HERE / "start/upstream/baseline.json")}
    copies, rem = divmod(len(values), len(baseline))
    expected = {f"{i}-{key}.txt":v for i in range(copies) for key,v in baseline.items()}
    spec = scenario()
    expected[f"0-{spec['key']}.txt"] = spec["new_rows"]
    assert copies and not rem and values == expected
    assert summary["equal"] and summary["changed_parts"] == 1 and summary["parts"] == len(expected)
    assert summary["candidate_bytes"] == sum(len(f"{v}\n".encode()) for v in values.values())
    assert summary["old_bytes"] == copies * sum(len(f"{v}\n".encode()) for v in baseline.values())
    alerts = read(root / "alerts.json")
    assert [(r["age_s"], r["signals"]) for r in alerts] == [(900,["stale coverage"]), (60,[]), (60,["task failed"])]
    print("PASS candidate values, capacity and three alert decisions")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=HERE / "out")
    check(p.parse_args().out)
