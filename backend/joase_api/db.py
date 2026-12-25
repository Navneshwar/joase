from contextlib import contextmanager
from datetime import datetime
import json
from pathlib import Path
import sqlite3

VERSION = 2
DEFAULTS = dict(knight="milanese", knight_size="large", reduced_motion=False, quality="high", ai=True)
# Chosen by test on a 4 GB graphics card: it fits completely and answers in under a second.
MODELS = dict(chat_model="qwen2.5-coder:3b", embed_model="embeddinggemma")
SCHEMA = """
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS progress(problem TEXT PRIMARY KEY,code TEXT,help INTEGER DEFAULT 0,
  revealed TEXT,solved INTEGER DEFAULT 0,level INTEGER DEFAULT 0,due TEXT,pointer_used INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, problem TEXT NOT NULL,topic TEXT NOT NULL,
 title TEXT NOT NULL, at TEXT NOT NULL,day TEXT NOT NULL,code TEXT NOT NULL,diff TEXT NOT NULL,
 mode TEXT NOT NULL,passed INTEGER NOT NULL,failure TEXT,help INTEGER NOT NULL,
 label TEXT,corrected INTEGER DEFAULT 0,description TEXT,vector TEXT,ms INTEGER NOT NULL,
 qualified INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS custom(id TEXT PRIMARY KEY,data TEXT NOT NULL,at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS episodes ON attempts(label,problem,day);
"""


class Store:
    def __init__(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True,exist_ok=True)
        self.path = folder/"joase.sqlite3"
        existing = self.path.exists()
        with self.connect() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > VERSION:
                raise ValueError("This database needs a newer version of JOASE.")
            if existing and version < VERSION:
                stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S-%f")
                backup = sqlite3.connect(folder/f"joase-{stamp}.sqlite3")
                try:
                    db.backup(backup)
                finally:
                    backup.close()
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("BEGIN IMMEDIATE;"+SCHEMA)
            for key,v in dict(DEFAULTS,**MODELS).items():
                db.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",(key,json.dumps(v)))
            for key,v in MODELS.items():
                db.execute("UPDATE settings SET value=? WHERE key=? AND value=?",(json.dumps(v),key,'""'))
            db.execute(f"PRAGMA user_version={VERSION}")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path,timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()


def settings(db):
    return {k:json.loads(v) for k,v in db.execute("SELECT key,value FROM settings")}


def progress(db, pid):
    db.execute("INSERT OR IGNORE INTO progress(problem) VALUES(?)",(pid,))
    return db.execute("SELECT * FROM progress WHERE problem=?",(pid,)).fetchone()

