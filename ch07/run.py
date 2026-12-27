"""Build a checked desk handoff from two named deliveries.
Book: Chapter 7, section 7.3
Run: python ch07/run.py --from ch05/out ch06/out
"""
import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from bundles import HERE, count, digest, inputs, inventory, write
from quality import assess


def build(five, six, extra, out):
    inputs(five, six, extra)
    accepted, rejected = assess(five, six, extra)
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "out"
        for source, name in [(five, "ch05"), (six, "ch06"), (extra, "supplement")]:
            shutil.copytree(source, stage / "raw" / name)
        write(stage / "accepted.json", accepted)
        write(stage / "rejected.json", rejected)
        names = sorted(inventory(stage))
        write(stage / "manifest.json", dict(batch="desk-104", version="ch07-v1",
              source=["ch05", "ch06", "supplement"], files={n: digest(stage/n) for n in names},
              rows={n: count(stage/n) for n in names}))
        if out.exists():
            if (out / "manifest.json").read_bytes() == (stage / "manifest.json").read_bytes():
                from check import check
                check(out)
                return
            raise ValueError("destination already contains another run; choose a new --out")
        stage.rename(out)
    print(f"accepted={len(accepted)} rejected={len(rejected)}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="sources", type=Path, nargs=2,
                   default=[HERE/"start/ch05", HERE/"start/ch06"])
    p.add_argument("--supplement", type=Path, default=HERE/"start/supplement")
    p.add_argument("--out", type=Path, default=HERE/"out")
    args = p.parse_args()
    try:
        build(*args.sources, args.supplement, args.out)
    except (ValueError, KeyError, OSError) as exc:
        p.exit(1, f"STOP: {exc}\n")
