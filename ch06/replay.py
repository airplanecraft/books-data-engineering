"""Replay the published order of a local event feed.
Book: Chapter 6, section 6.2
Run: python ch06/run.py
"""
import csv
import io


# region: cursor
def cursor(event: dict) -> list:
    return [event["arrived_at"], event["position"]]
# endregion


def replay(snapshot: dict, pages: list, receipts: bytes) -> tuple[list, list, int]:
    rows = csv.DictReader(io.StringIO(receipts.decode("utf-8")))
    current = {(row["order_id"], row["leg"]): row for row in rows}
    position = snapshot["end_position"]
    previous = snapshot["cursor"]
    if previous[1] != position:
        raise ValueError("snapshot boundary disagrees with cursor")
    seen = {}
    for page_number, page in enumerate(pages, 1):
        # region: page
        if page["version"] != snapshot["feed_version"]:
            raise ValueError(f"page {page_number}: source version changed")
        if page["number"] != page_number or page["after"] != previous:
            raise ValueError(f"page {page_number}: broken continuation")
        # endregion
        for event in page["events"]:
            number = event["position"]
            if number in seen:
                if seen[number] != event:
                    raise ValueError(f"conflicting repeat at {number}")
                continue
            # region: boundary
            if number != position + 1:
                message = f"expected position {position + 1}, found {number}"
                raise ValueError(message)
            if cursor(event) <= previous:
                raise ValueError("arrival cursor moved backwards")
            # endregion
            key = (event["order_id"], event["leg"])
            operation = event["operation"]
            if operation == "delete":
                current.pop(key, None)
            elif operation == "set_status":
                current[key]["status"] = event["status"]
            elif operation != "attach_photo":
                raise ValueError(f"unknown operation {operation}")
            seen[number] = event
            position, previous = number, cursor(event)
        expected_next = previous if page_number < snapshot["page_count"] else None
        if page["next"] != expected_next:
            raise ValueError(f"page {page_number}: invalid next cursor")
    if len(pages) != snapshot["page_count"] or position != snapshot["feed_end"]:
        raise ValueError("incomplete feed")
    return list(current.values()), list(seen.values()), position
