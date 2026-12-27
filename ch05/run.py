"""Write typed Parquet copies and a month-partitioned gauge sample.
Book: Chapter 5, section 5.2
Run: python ch05/run.py
"""
import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from storage import HERE, INCOMING, TABLES, compare, count_rows, digest, table, verified


def build(source: Path, out: Path) -> None:
    verified(source, INCOMING)
    supplement = HERE / "start/supplement"
    verified(supplement, {"readings.csv"})
    if out.is_relative_to(source) or source.is_relative_to(out) or out.is_relative_to(HERE / "start"):
        raise ValueError("choose a separate output directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temp, duckdb.connect() as db:
        stage = Path(temp) / "package"
        origins = {}
        for name in sorted(INCOMING | {"manifest.json"}):
            target = stage / "upstream" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target)
            origins["upstream/" + name] = "ch04/out/" + name
        shutil.copytree(supplement, stage / "supplement")
        for name in ("manifest.json", "readings.csv"):
            origins["supplement/" + name] = "ch05/start/supplement/" + name
        (stage / "parquet").mkdir()
        for name, key in TABLES.items():
            original = table(db, stage / "upstream" / name)
            target = stage / "parquet" / (Path(name).stem + ".parquet")
            # region: roundtrip
            original.write_parquet(str(target))
            stored = db.read_parquet(str(target))
            # endregion
            compare(db, original, stored, key)
            origins[target.relative_to(stage).as_posix()] = "upstream/" + name
        readings = db.read_csv(str(stage / "supplement/readings.csv"))
        readings.create_view("readings")
        monthly = db.sql((HERE / "months.sql").read_text())
        monthly.write_parquet(str(stage / "months"), partition_by=["month"])
        stored = db.read_parquet(str(stage / "months/*/*.parquet"), hive_partitioning=True)
        compare(db, monthly, stored, "reading_id")
        for path in (stage / "months").rglob("*.parquet"):
            origins[path.relative_to(stage).as_posix()] = "supplement/readings.csv"
        entries = {name: {"source": origin, "rows": count_rows(db, stage / name)}
                   for name, origin in sorted(origins.items())}
        manifest = dict(rule_version="layout-v1", batch=digest(source / "manifest.json"),
                        supplement_batch="gauge-demo-01", entries=entries,
                        files={name: digest(stage / name) for name in entries})
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        if out.exists():
            existing = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
            if existing != set(entries) | {"manifest.json"} or not (out / "manifest.json").is_file():
                raise ValueError("choose an empty new path or a previous complete output")
            backup = Path(temp) / "previous"
            out.rename(backup)
            try:
                stage.rename(out)
            except OSError:
                backup.rename(out)
                raise
        else:
            stage.rename(out)
    print(f"converted tables={len(TABLES)}; differing rows=0")
    print("monthly readings=3; differing rows=0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    try:
        build(args.source.resolve(), args.out.resolve())
    except (OSError, ValueError, KeyError, duckdb.Error) as error:
        parser.exit(1, f"STOP: {error}\n")
