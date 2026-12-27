"""Read the two values used to continue past a photo.
Book: Chapter 6, section 6.2
Run: python ch06/inspect_page.py
"""
import json
from pathlib import Path
from replay import cursor

# region: inspect
folder = Path(__file__).resolve().parent / "start" / "supplement"
for name in ("page-1.json", "page-2.json"):
    page = json.loads((folder / name).read_text(encoding="utf-8"))
    event = page["events"][0]
    print(name, event["photo_id"], *cursor(event))
# endregion
