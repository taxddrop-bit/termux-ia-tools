"""Private, transactional local history for interactive Gemini chat."""
import json
from pathlib import Path
import sqlite3
import time
import uuid
import zlib

PROFILE = Path.home() / ".config" / "gemini-api"


class Sessions:
    def __init__(self):
        PROFILE.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.db = sqlite3.connect(PROFILE / "chats.sqlite3", timeout=2)
        self.db.execute("CREATE TABLE IF NOT EXISTS chats "
                        "(id TEXT PRIMARY KEY, updated INTEGER, title TEXT, model TEXT, data TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS action_details "
                        "(id TEXT PRIMARY KEY, content BLOB NOT NULL)")
        self.key = None
        self.revision = None

    def choices(self, root=None):
        query = "SELECT id,title,model,updated FROM chats"
        args = ()
        if root is not None:
            query += " WHERE json_extract(data, '$.root') = ?"
            args = (root,)
        return list(self.db.execute(query + " ORDER BY updated DESC", args))

    def get(self, key):
        row = self.db.execute("SELECT updated,data FROM chats WHERE id=?", (key,)).fetchone()
        if row is None:
            return None
        self.key = key
        self.revision = row[0]
        return json.loads(row[1])

    def detail(self, key):
        row = self.db.execute("SELECT content FROM action_details WHERE id=?", (key,)).fetchone()
        if row is None:
            return "Details unavailable."
        try:
            return zlib.decompress(row[0]).decode("utf-8", errors="replace")
        except zlib.error:
            return "Could not read saved details."

    def save(self, state, details=None):
        stamp = time.time_ns()
        values = (stamp, state["title"], state["model"], json.dumps(state, ensure_ascii=False))
        with self.db:
            for key, text in (details or {}).items():
                self.db.execute("INSERT OR IGNORE INTO action_details VALUES (?,?)",
                                (key, zlib.compress(text.encode("utf-8"), level=1)))
            if self.key and self.db.execute(
                    "UPDATE chats SET updated=?,title=?,model=?,data=? WHERE id=? AND updated=?",
                    (*values, self.key, self.revision)).rowcount:
                fork = False
            else:
                fork = self.key is not None
                self.key = uuid.uuid4().hex
                self.db.execute("INSERT INTO chats VALUES (?,?,?,?,?)", (self.key, *values))
        self.revision = stamp
        return fork
