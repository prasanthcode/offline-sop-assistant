"""Tamper-evident audit log: SQLite rows chained with SHA-256 (each row hashes the previous row)."""
import datetime
import hashlib
import json
import sqlite3

from config import AUDIT_DB


def _conn():
    return sqlite3.connect(AUDIT_DB)


def init():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS audit(
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, user TEXT, question TEXT,
            answer TEXT, sources TEXT, model TEXT, refused INTEGER, prev_hash TEXT, hash TEXT)""")


def _digest(prev, ts, user, question, answer, sources, model, refused):
    payload = json.dumps([prev, ts, user, question, answer, sources, model, refused], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def log(user, question, answer, sources, model, refused):
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    src = json.dumps(sources, ensure_ascii=False)
    with _conn() as c:
        row = c.execute("SELECT hash FROM audit ORDER BY id DESC LIMIT 1").fetchone()
        prev = row[0] if row else "GENESIS"
        h = _digest(prev, ts, user, question, answer, src, model, int(refused))
        c.execute("INSERT INTO audit(ts,user,question,answer,sources,model,refused,prev_hash,hash) VALUES(?,?,?,?,?,?,?,?,?)",
                  (ts, user, question, answer, src, model, int(refused), prev, h))


def read_all():
    with _conn() as c:
        cur = c.execute("SELECT id,ts,user,question,answer,sources,model,refused,hash FROM audit ORDER BY id DESC")
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def verify():
    """Returns (ok, first_bad_id). Detects edited or deleted rows."""
    prev = "GENESIS"
    with _conn() as c:
        for r in c.execute("SELECT id,ts,user,question,answer,sources,model,refused,prev_hash,hash FROM audit ORDER BY id"):
            rid, ts, user, q, a, src, model, refused, prev_hash, h = r
            if prev_hash != prev or _digest(prev, ts, user, q, a, src, model, refused) != h:
                return False, rid
            prev = h
    return True, None
