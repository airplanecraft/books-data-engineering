"""Inspect missing fields and convert an offset timestamp.
Book: Chapter 2, section 2.3
Run: python ch02/examples.py
"""
import json
from datetime import datetime, timezone

# region: inspect
for document in ('{}', '{"received_at":null}', '{"amount":0}'):
    record = json.loads(document)
    print(list(record.items()))
# endregion

# region: clock
stamp = datetime.fromisoformat("2026-10-01T00:15:00+02:00")
print(stamp.astimezone(timezone.utc).isoformat())
# endregion
