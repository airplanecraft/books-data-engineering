"""Seal a full receipt file together with its incremental feed.
Book: Chapter 6, section 6.4
Run: python ch06/run.py
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from files import UPSTREAM, checked, csv_bytes, digest, encode, records
from replay import replay

HERE = Path(__file__).resolve().parent
PAGE_FILES = {f"page-{n}.json" for n in range(1, 4)}
SUPPLEMENT = PAGE_FILES | {"snapshot.json"}


def build(source: Path, supplement: Path) -> tuple[dict, dict]:
    supplied = checked(supplement, SUPPLEMENT)
    snapshot = json.loads(supplied["snapshot.json"])
    if json.loads(supplied["manifest.json"])["batch"] != snapshot["batch"]:
        raise ValueError("supplement batch mismatch")
    originals = checked(source, UPSTREAM, snapshot["upstream_manifest"])
    # region: inputs
    receipts = originals["receipts.csv"]
    pages = [json.loads(supplied[name]) for name in sorted(PAGE_FILES)]
    rows, events, end = replay(snapshot, pages, receipts)
    # endregion
    data = {"source/" + name: raw for name, raw in originals.items()}
    data.update({"supplement/" + name: raw for name, raw in supplied.items()})
    data.update({"receipts.csv": csv_bytes(rows), "events.json": encode(events)})
    manifest = {"source": "ch03+refund-feed", "version": "capture-v1",
                "batch": snapshot["batch"], "feed_version": snapshot["feed_version"],
                "start_position": snapshot["end_position"], "end_position": end,
                "files": {name: digest(raw) for name, raw in sorted(data.items())},
                "rows": {name: records(name, raw) for name, raw in sorted(data.items())}}
    return data, manifest


def publish(out: Path, data: dict, manifest: dict) -> None:
    contents = {**data, "manifest.json": encode(manifest)}
    if out.exists():
        names = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        if names != set(contents) or any((out / n).read_bytes() != raw for n, raw in contents.items()):
            raise ValueError("existing output differs; choose a fresh --out")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "batch"
        for name, raw in contents.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        stage.rename(out)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="source", type=Path, default=HERE / "start")
    parser.add_argument("--feed", type=Path)
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    work = HERE / "work"
    try:
        if not work.exists():
            shutil.copytree(HERE / "start", work)
        source = work if args.source == HERE / "start" else args.source
        feed = args.feed or work / "supplement"
        if any(args.out.resolve().is_relative_to(p.resolve()) for p in
               (source, feed, HERE / "start", HERE / "challenge")):
            raise ValueError("choose an output outside the inputs")
        data, manifest = build(source, feed)
        publish(args.out, data, manifest)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        parser.exit(1, f"STOP: {error}\n")
    print(f"batch={manifest['batch']} positions={manifest['start_position']}..{manifest['end_position']}")
    print(f"events={manifest['rows']['events.json']} receipts={manifest['rows']['receipts.csv']}")
    print(data["receipts.csv"].decode().strip())


if __name__ == "__main__":
    main()
