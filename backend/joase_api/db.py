from contextlib import contextmanager
from datetime import datetime
import json
from pathlib import Path
import sqlite3

VERSION = 5
DEFAULTS = dict(roast="cheeky", exam="", focus="", code_size=15, knight="milanese", knight_size="large", reduced_motion=False, quality="high", ai=True, goal=3)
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
CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,text TEXT NOT NULL,at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS remarks(problem TEXT PRIMARY KEY,text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS quiz(id INTEGER PRIMARY KEY,problem TEXT NOT NULL,picked TEXT NOT NULL,correct INTEGER NOT NULL,day TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS interviews(id INTEGER PRIMARY KEY,at TEXT NOT NULL,minutes INTEGER NOT NULL,problems TEXT NOT NULL,after INTEGER NOT NULL,result TEXT);
CREATE TABLE IF NOT EXISTS activity(day TEXT PRIMARY KEY,runs INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS cards(id TEXT PRIMARY KEY,level INTEGER NOT NULL,due TEXT NOT NULL,first TEXT NOT NULL,last TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS training(id INTEGER PRIMARY KEY,game TEXT NOT NULL,problem TEXT NOT NULL,won INTEGER NOT NULL,day TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS episodes ON attempts(label,problem,day);
"""

# Columns that came later. test, track, drafts: a test paper and the code written in it. redo: the draft of the review that is due.
# counted: a first solve or a finished review, for the daily goal. old: how often an own question was changed after this attempt.
LATER = [("interviews","test","INTEGER"),("interviews","track","TEXT"),("interviews","drafts","TEXT NOT NULL DEFAULT '{}'"),
         # rival: the result of a friend in the same test
         ("interviews","rival","TEXT"),
         ("progress","redo","TEXT"),("attempts","counted","INTEGER NOT NULL DEFAULT 0"),("attempts","old","INTEGER NOT NULL DEFAULT 0"),
         # seconds: time spent on a question until its first solve
         ("progress","seconds","INTEGER NOT NULL DEFAULT 0"),("attempts","seconds","INTEGER")]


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
                self.copy()
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("BEGIN IMMEDIATE;"+SCHEMA)
            for table, name, kind in LATER:
                if name not in {r["name"] for r in db.execute(f"PRAGMA table_info({table})")}:
                    db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")
                    if name == "counted":
                        db.execute("UPDATE attempts SET counted=qualified")
            for key,v in dict(DEFAULTS,**MODELS).items():
                db.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",(key,json.dumps(v)))
            for key,v in MODELS.items():
                db.execute("UPDATE settings SET value=? WHERE key=? AND value=?",(json.dumps(v),key,'""'))
            db.execute(f"PRAGMA user_version={VERSION}")

    def copy(self):
        """A safety copy beside the database."""
        target = sqlite3.connect(self.path.with_name(f"joase-{datetime.now():%Y-%m-%d-%H%M%S-%f}.sqlite3"))
        try:
            with self.connect() as db:
                db.backup(target)
        finally:
            target.close()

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
    cfg = {k:json.loads(v) for k,v in db.execute("SELECT key,value FROM settings")}
    # A plan or a copy from before 0.7.1 names a study list that no longer exists. The list of the same size takes its place.
    cfg["focus"] = {"75":"first-75","150":"core-150","50":"sql-50"}.get(cfg.get("focus","").split("-")[-1],"")
    return cfg


def progress(db, pid):
    db.execute("INSERT OR IGNORE INTO progress(problem) VALUES(?)",(pid,))
    return db.execute("SELECT * FROM progress WHERE problem=?",(pid,)).fetchone()

