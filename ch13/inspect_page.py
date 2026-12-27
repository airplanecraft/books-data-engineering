"""Inspect boundaries in a supplied extracted page.
Book: Chapter 13, section 13.3
Run: python ch13/inspect_page.py
"""
import argparse
from documents import passages
from files import HERE, read


def inspect(doc, width):
    for span in passages(doc):
        start, end = span["start"], span["end"]
        print(f"line={span['line']} column={span['column']} [{start},{end}) {span['text']}")
        if width:
            for pos in range(start, end, width):
                stop = min(pos + width, end)
                print(f"  [{pos},{stop}) {doc['text'][pos:stop]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--doc", default="home-terms")
    parser.add_argument("--version", type=int, default=2)
    parser.add_argument("--width", type=int, default=0)
    args = parser.parse_args()
    if args.width < 0:
        parser.error("width must be nonnegative")
    docs = read(HERE/"start/supplement/documents.json")
    matches = [d for d in docs if (d["doc_id"], d["version"]) == (args.doc, args.version)]
    if len(matches) != 1:
        parser.error("choose a document and version in documents.json")
    inspect(matches[0], args.width)
