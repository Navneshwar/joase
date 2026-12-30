"""Two files for the learner: a printable notebook of everything solved, and the way back from a saved copy."""
from html import escape
import json
import re
import sqlite3
from datetime import date, datetime

from fastapi import HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, StrictBool

from . import custom, memory, review

TABLES = ("attempts", "progress", "custom", "notes", "remarks", "quiz", "interviews", "training", "activity", "cards")
STYLE = """body{font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:32px auto;padding:0 20px;color:#1d2b4f}h1{margin-bottom:0}h2{margin-top:40px;border-bottom:3px solid #2453bd;padding-bottom:4px}
article{break-inside:avoid;margin:22px 0;padding:16px 20px;border:1px solid #cfd8e6;border-radius:12px}h3{margin:0}pre{background:#edf2f8;padding:12px;border-radius:8px;white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.45 Consolas,monospace}
code{font-family:Consolas,monospace;background:#edf2f8;padding:0 4px;border-radius:4px}.soft{color:#55617f;margin:2px 0}.note{border-left:4px solid #ffb02e;padding-left:12px;white-space:pre-wrap}@media print{body{margin:0}article{border-color:#999}}"""


class Restore(BaseModel):
    confirm: StrictBool
    data: dict


def prose(text):
    text = escape(text)
    text = re.sub(r"```\w*\n?(.*?)```", lambda m: f"<pre>{m[1]}</pre>", text, flags=re.S)
    return "".join(f"<p>{p}</p>" for p in re.sub(r"`([^`\n]+)`", r"<code>\1</code>", text).split("\n\n"))


def notebook(db, catalog, methods):
    solved = {r["problem"] for r in db.execute("SELECT problem FROM progress WHERE solved=1")}
    code = {r["problem"]: r["code"] for r in db.execute("SELECT problem, code FROM attempts WHERE passed=1 AND mode='submit' AND old=0 ORDER BY id")}
    remarks = {r["problem"]: r["text"] for r in db.execute("SELECT * FROM remarks") if r["text"].strip()}
    slips = {}
    for r in db.execute("SELECT DISTINCT problem, label FROM attempts WHERE label IS NOT NULL AND label!='other'"):
        slips.setdefault(r["problem"], []).append(memory.TITLES.get(r["label"], r["label"]))
    parts = []
    groups = [(t["title"], tid) for tid, t in catalog.topics.items()] + [("My own problems", custom.TOPIC)]
    count = 0
    for title, tid in groups:
        items = [p for p in catalog.problems.values() if p["topic"] == tid and (p["id"] in solved or p["id"] in remarks)]
        if not items:
            continue
        parts.append(f"<h2>{escape(title)}</h2>")
        for p in items:
            count += 1
            method = methods.get(p.get("method"))
            facts = [p["difficulty"].capitalize() if p["difficulty"] != "own" else "", p.get("asked") or "", method["title"] if method else "", f"Time {p['time']}, memory {p['space']}" if p.get("time") and p["id"] in solved else ""]
            parts.append(f"<article><h3>{escape(p['title'])}</h3><p class='soft'>{escape(', '.join(f for f in facts if f))}</p>{prose(p['statement'])}"
                         + (f"<pre>{escape(code[p['id']].strip())}</pre>" if p["id"] in code else "")
                         + (f"<p><b>My notes</b></p><div class='note'>{escape(remarks[p['id']])}</div>" if p["id"] in remarks else "")
                         + (f"<p class='soft'>What went wrong on the way: {escape(', '.join(slips[p['id']]).lower())}</p>" if p["id"] in slips else "") + "</article>")
    body = "".join(parts) or "<p>Nothing solved yet. This notebook fills itself.</p>"
    return f"<!doctype html><html lang='en'><meta charset='utf-8'><title>My JOASE notebook</title><style>{STYLE}</style><h1>My notebook</h1><p class='soft'>{count} {'question' if count == 1 else 'questions'}, {review.today()}</p>{body}</html>"


def check(data):
    """Refuses a file that is not a copy of JOASE, before anything is touched."""
    if not all(isinstance(data.get(t), list) for t in ("settings", "attempts", "progress")):
        raise ValueError("This file is not a saved copy of JOASE.")
    for t in TABLES:
        if not isinstance(data.get(t, []), list) or not all(isinstance(r, dict) for r in data.get(t, [])):
            raise ValueError("This file is damaged.")
    # Other pages trust these values, so each one is read here once.
    for r in data["attempts"]:
        datetime.fromisoformat(r["at"]), date.fromisoformat(r["day"])
        if not isinstance(r["problem"], str) or not isinstance(r["code"], str) or (r["label"] and not isinstance(json.loads(r["failure"])["kind"], str)):
            raise ValueError("This file is damaged.")
    for r in data["progress"]:
        if not isinstance(r["problem"], str) or not isinstance(r.get("code") or "", str):
            raise ValueError("This file is damaged.")
        [date.fromisoformat(r[k]) for k in ("due", "revealed") if r.get(k)]
    for r in data.get("interviews", []):
        datetime.fromisoformat(r["at"]), datetime.fromisoformat(r["result"] or r["at"])
        if not isinstance(json.loads(r["problems"]), list) or not isinstance(json.loads(r.get("drafts") or "{}"), dict) or type(r["minutes"]) is not int or not isinstance(json.loads(r.get("rival") or "[]"), list):
            raise ValueError("This file is damaged.")
    for r in data.get("cards", []):
        date.fromisoformat(r["due"])
    for t in ("training", "activity", "quiz"):
        [date.fromisoformat(r["day"]) for r in data.get(t, [])]
    for r in data.get("custom", []):
        p = json.loads(r["data"])
        if not isinstance(p, dict) or p.get("topic") != custom.TOPIC or p.get("id") != r["id"] or not all(k in p for k in ("title", "statement", "tests", "function", "starter", "compare", "difficulty", "examples", "hints")):
            raise ValueError("An own problem in this file is damaged.")


def add(app, store, catalog, settings_model, reload):
    @app.get("/api/notebook")
    def pages():
        with store.connect() as db:
            return HTMLResponse(notebook(db, catalog, app.state.methods))

    @app.post("/api/restore")
    def restore(body: Restore):
        if not body.confirm:
            raise HTTPException(400, "Confirm first.")
        try:
            check(body.data)
            wanted = {r["key"]: json.loads(r["value"]) for r in body.data["settings"]}
        except (ValueError, KeyError, TypeError) as exc:
            raise HTTPException(422, str(exc) if type(exc) is ValueError else "This file is damaged.") from None
        store.copy()
        try:
            with store.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                for t in TABLES:
                    db.execute(f"DELETE FROM {t}")
                    known = {r["name"] for r in db.execute(f"PRAGMA table_info({t})")}
                    for row in body.data.get(t, []):
                        if t == "attempts" and "counted" not in row:  # saved before 0.3
                            row = dict(row, counted=row.get("qualified", 0))
                        keep = {k: v for k, v in row.items() if k in known and v is not None}
                        if keep:
                            db.execute(f"INSERT INTO {t}({','.join(keep)}) VALUES({','.join('?' * len(keep))})", list(keep.values()))
                now = {r["key"]: json.loads(r["value"]) for r in db.execute("SELECT * FROM settings")}
                try:
                    chosen = settings_model(**{k: wanted.get(k, now[k]) for k in settings_model.model_fields}).model_dump()
                except ValueError:
                    chosen = {}  # odd settings are no reason to refuse the progress
                db.executemany("UPDATE settings SET value=? WHERE key=?", [(json.dumps(v), k) for k, v in chosen.items()])
        except (sqlite3.Error, OverflowError) as exc:
            raise HTTPException(422, "This file does not fit. Nothing was changed.") from exc
        reload()
        return dict(ok=True, solved=sum(bool(r.get("solved")) for r in body.data["progress"]), at=datetime.now().isoformat())
