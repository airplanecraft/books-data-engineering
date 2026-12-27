"""Fold one ordered log into five-minute UTC windows.
Book: Chapter 21, section 21.2
Run: python ch21/run.py
"""
from datetime import datetime, timedelta, timezone


def stamp(value):
    return value.isoformat(timespec="seconds").replace("+00:00", "Z")


def clock(value):
    value = datetime.fromisoformat(value)
    if value.tzinfo is None:
        raise ValueError("missing timezone")
    return value.astimezone(timezone.utc)


def replay(events, lag=2):
    if lag < 0:
        raise ValueError("negative allowance")
    totals, journal = {}, []
    latest = previous_arrival = None
    for position, event in enumerate(events, 1):
        happened, arrived = clock(event["event_at"]), clock(event["arrived_at"])
        if event["position"] != position or (previous_arrival and arrived < previous_arrival):
            raise ValueError("broken append order")
        if happened > arrived or type(event["rows"]) is not int or event["rows"] < 0:
            raise ValueError("invalid event")
        # region: replay
        previous_arrival = arrived
        minute = happened.minute // 5 * 5
        start = happened.replace(minute=minute, second=0, microsecond=0)
        end = start + timedelta(minutes=5)
        frontier = latest - timedelta(minutes=lag) if latest else None
        closed = frontier is not None and end <= frontier
        key = stamp(start)
        before = totals.get(key, 0)
        totals[key] = before + event["rows"]
        journal.append(dict(position=position, start=key, before=before,
                            after=totals[key],
                            frontier=stamp(frontier) if frontier else None,
                            action="revise" if closed else "accumulate"))
        latest = max(happened, latest) if latest else happened
        # endregion
    return [dict(start=k, rows=v) for k, v in sorted(totals.items())], journal
