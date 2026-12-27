"""Measure two file-based update paths over prepared partitions.
Book: Chapter 20, section 20.2
Run: python ch20/run.py
"""
import time
import tracemalloc


def prepare(root, baseline, revisions, spec, copies):
    old, fresh, delta = [root / name for name in ("old", "snapshot", "delta")]
    for path in (old, fresh, delta):
        path.mkdir()
    for shard in range(copies):
        for key, rows in baseline:
            name = f"{shard}-{key}.txt"
            (old / name).write_bytes(f"{rows}\n".encode())
        for record in revisions:
            key, rows = record["key"], record["rows"]
            name = f"{shard}-{key}.txt"
            if shard == 0 and key == spec["key"]:
                rows = spec["new_rows"]
                (delta / name).write_bytes(f"{rows}\n".encode())
            (fresh / name).write_bytes(f"{rows}\n".encode())
    return old, fresh, delta


# region: measure
def measure(root, mode, old, fresh, delta):
    stage = root / mode
    stage.mkdir()
    source = fresh if mode == "full" else delta
    read_bytes = written = touched = 0
    tracemalloc.start()
    started = time.perf_counter_ns()
    try:
        for part in source.iterdir():
            payload = part.read_bytes()
            read_bytes += len(payload)
            (stage / part.name).write_bytes(payload)
            written += len(payload)
            touched += 1
        elapsed = time.perf_counter_ns() - started
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    metrics = dict(elapsed_ns=elapsed, python_peak_bytes=peak, parts=touched,
                   read_bytes=read_bytes, written_bytes=written,
                   temp_peak_bytes=sum(p.stat().st_size for p in stage.iterdir()),
                   parts_per_second=round(touched * 1e9 / elapsed, 1))
    visible = {}
    if mode == "incremental":
        visible.update({p.name: p.read_bytes() for p in old.iterdir()})
    visible.update({p.name: p.read_bytes() for p in stage.iterdir()})
    return visible, metrics
# endregion
