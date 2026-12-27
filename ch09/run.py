"""Merge verified refund notifications and retain evidence of superseded states.
Book: Chapter 9, section 9.4
Run: python ch09/run.py
"""
import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from files import HERE, descriptor, read, upstream_names, verify, write
from merge import apply, full, notifications

EXTRA = {"current.json", "notifications.json", "ch08-manifest.json"}


def build(source, out):
    supplement = HERE / "start/supplement"
    for protected in (source, HERE / "start"):
        if out.resolve().is_relative_to(protected.resolve()) or protected.resolve().is_relative_to(out.resolve()):
            raise ValueError("input and output overlap")
    names = upstream_names()
    verify(source, names, "ch08-v1", "ch07")
    verify(supplement, {"events.json"}, "ch09-sample-v1", "supplement")
    refund = notifications(source)
    updates = read(supplement / "events.json")
    seen, versions, state = {}, {}, {}
    for chunk in (refund[:2], refund[2:], updates[:2], updates[2:]):
        apply(chunk, seen, versions, state)
    rows = refund + updates
    result = [state[k] for k in sorted(state)]
    if result != full(rows):
        raise ValueError("incremental state differs from full rebuild")
    print("settled cents across deliveries:", sum(r["amount_cents"] for r in refund if r["status"] == "settled"))
    print("settled cents across current legs:", sum(r["amount_cents"] for r in result if r["status"] == "settled"))
    print("subscription:", state[("SUB-17", "email")]["status"], "| full rebuild matches")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "stage"
        shutil.copytree(source, stage)
        (stage / "manifest.json").rename(stage / "ch08-manifest.json")
        write(stage / "notifications.json", rows)
        write(stage / "current.json", result)
        names |= EXTRA
        write(stage / "manifest.json", descriptor(stage, names, "ch09-v1", "ch08"))
        if out.exists():
            verify(out, names, "ch09-v1", "ch08")
            out.rename(Path(tmp) / "previous")
        stage.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start/upstream")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    a = parser.parse_args()
    build(a.source, a.out)
