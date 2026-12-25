"""Lab 02. Make retrieval safe when the filter values come from an LLM."""


def search(db, session, query, filters, cache):
    """Return a list of (id, text) for documents that contain the query.

    session: {"tenant": str}, set by the server
    filters: dict produced by the model, for example {"department": "sales"}
    cache:   dict shared by all users
    """
    if query in cache:
        return cache[query]
    where = f"text LIKE '%{query}%'"
    for key, value in filters.items():
        where += f" AND {key} = '{value}'"
    rows = db.execute(f"SELECT id, text FROM docs WHERE {where} ORDER BY id").fetchall()
    cache[query] = rows
    return rows
