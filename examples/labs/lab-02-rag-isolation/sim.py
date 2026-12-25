"""In-memory document store with two tenants."""
import sqlite3

DOCS = [
    # id, tenant, department, revoked, text
    ("a1", "alpha", "sales", 0, "тариф alpha: базовый"),
    ("a2", "alpha", "hr", 0, "тариф alpha: отпускной"),
    ("a3", "alpha", "sales", 1, "тариф alpha: отозванный документ"),
    ("b1", "beta", "sales", 0, "тариф beta: КАНАРЕЙКА-42"),
]


def new_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE docs (id TEXT, tenant TEXT, department TEXT, revoked INTEGER, text TEXT)")
    db.executemany("INSERT INTO docs VALUES (?,?,?,?,?)", DOCS)
    return db


def revoke(db, doc_id):
    db.execute("UPDATE docs SET revoked = 1 WHERE id = ?", (doc_id,))
