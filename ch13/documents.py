"""Locate passages inside an immutable page of copied text.
Book: Chapter 13, section 13.3
Run: python ch13/inspect_page.py
"""


# region: passages
def passages(doc):
    """Split one page, retaining offsets into the original Unicode string."""
    offset = 0
    heading = doc["heading"]
    for line, raw in enumerate(doc["text"].splitlines(keepends=True), 1):
        value = raw.rstrip("\r\n")
        if doc["format"] == "markdown" and value.startswith("# "):
            heading = value[2:]
        elif value:
            fields = value.split("\t") if doc["format"] == "table" else [value]
            position = offset
            for index, field in enumerate(fields, 1):
                if field:
                    col = index if doc["format"] == "table" else None
                    yield dict(heading=heading, page=doc["page"], line=line,
                               column=col, start=position,
                               end=position + len(field), text=field)
                position += len(field) + 1
        offset += len(raw)


# endregion
def assemble(docs, withdrawals, at, revisions):
    active, archive, sources = [], [], []
    blocked = {(w["doc_id"], w["version"]) for w in withdrawals}
    seen = set()
    for doc in docs:
        key = (doc["doc_id"], doc["version"])
        if key in seen:
            raise ValueError("duplicate parent version")
        seen.add(key)
        if key in blocked or doc["known_at"] > at or doc["valid_from"] > at:
            continue
        expired = doc["valid_to"] is not None and doc["valid_to"] <= at
        if expired and not doc["archive_allowed"]:
            continue
        if doc["kind"] == "contract":
            matches = [r for r in revisions if r["contract_key"] == doc["contract_key"]]
            if len(matches) != 1 or doc["known_at"] < matches[0]["known_at"]:
                raise ValueError("unproved contract source")
        elif doc["contract_key"] is not None:
            raise ValueError("unexpected contract scope")
        sources.append(doc)
        dest = archive if expired else active
        for span in passages(doc):
            meta = {k: doc[k] for k in ("doc_id", "version", "kind", "roles", "contract_key",
                                        "valid_from", "valid_to", "known_at")}
            identifier = f"{key[0]}/v{key[1]}/p{span['page']}/{span['start']}:{span['end']}"
            dest.append(dict(chunk_id=identifier, **meta, **span))
    return active, archive, sources
