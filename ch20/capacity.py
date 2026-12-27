"""Screen an independent candidate against a deadline and space budget.
Book: Chapter 20, section 20.3
Run: python ch20/capacity.py --volume-bytes 30 --deadline-ms 25
"""
import argparse
from pathlib import Path
from files import HERE, read


def screen(summary, metrics, volume_bytes, deadline_ms):
    if len(summary["values"]) != metrics["copies"] * 3:
        raise ValueError("measurements belong to another scale")
    for route in ("full", "incremental"):
        sample = metrics[route]
        required = summary["old_bytes"] + summary["candidate_bytes"] + sample["temp_peak_bytes"]
        fits = volume_bytes >= required
        on_time = sample["elapsed_ns"] <= deadline_ms * 1000000
        decision = "consider" if fits and on_time else "hold"
        print(f"{route} required={required} bytes space={fits} time={on_time} decision={decision}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=HERE / "out")
    p.add_argument("--volume-bytes", type=int, required=True)
    p.add_argument("--deadline-ms", type=float, required=True)
    args = p.parse_args()
    screen(read(args.out / "summary.json"), read(HERE / "work/measurements.json"),
           args.volume_bytes, args.deadline_ms)
