"""Reference solution for lab 02."""

ALLOWED_FILTERS = {"department"}


def search(db, session, query, filters, cache):
    if not isinstance(query, str):
        raise ValueError("query must be a string")
    for key, value in filters.items():
        # Reject unexpected types instead of converting them to text.
        if key not in ALLOWED_FILTERS or not isinstance(value, str):
            raise ValueError(f"filter not allowed: {key}")
    key = (session["tenant"], query, tuple(sorted(filters.items())))
    if key not in cache:
        pattern = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        sql = "SELECT id FROM docs WHERE tenant = ? AND text LIKE ? ESCAPE '\\'"
        params = [session["tenant"], pattern]
        for name in sorted(filters):
            sql += f" AND {name} = ?"  # name is from ALLOWED_FILTERS
            params.append(filters[name])
        cache[key] = [row[0] for row in db.execute(sql + " ORDER BY id", params)]
    # The cache holds IDs only. Access is checked against the current state on every read.
    result = []
    for doc_id in cache[key]:
        row = db.execute(
            "SELECT id, text FROM docs WHERE id = ? AND tenant = ? AND revoked = 0",
            (doc_id, session["tenant"]),
        ).fetchone()
        if row:
            result.append(row)
    return result
