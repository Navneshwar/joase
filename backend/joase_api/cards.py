"""Flashcards made from the lessons: which method, what does it cost, which tool, and the learner's own mistakes."""
from datetime import date, timedelta
import random
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel

from . import memory, review

NEW = 8  # new cards a day. More of them come back as a pile a week later.
MOST = 25
GAPS = (1, 3, 7, 16, 35, 90)


class Grade(BaseModel):
    grade: Literal["again", "hard", "good"]


def deck(db, track, methods, pages, theory=()):
    """All cards that exist, in the order in which they should be met."""
    if track == "theory":
        return {f"theory-{t['subject']}:{t['id']}": dict(kind=t["subject"], front=t["q"], back=t["a"], place=dict(screen="learn", theory=t["id"])) for t in theory}
    from .report import CURE
    found = {}
    made = []
    for label, cure in CURE.items():
        if (label in memory.SQL_ONLY) == (track == "sql") or label in memory.BOTH:
            n = memory.episodes(db, label)
            if n:
                made.append((n, label, cure))
    for n, label, cure in sorted(made, reverse=True)[:5]:
        found[f"own:{label}"] = dict(kind="Your mistake", front=f"“{memory.TITLES[label]}” happened to you {n} {'time' if n == 1 else 'times'}. What do you do against it?", back=cure, place=dict(screen="journal"))
    for m in methods.values():
        if m["track"] == track:
            signs = "\n".join(f"- {s}" for s in m["signs"][:3])
            found[f"spot:{m['id']}"] = dict(kind="Which method?", front=signs, answer=m["title"], back=m["idea"], place=dict(screen="learn", method=m["id"]))
    for t in pages.values():
        if t["track"] == track:
            found[f"tool:{t['id']}"] = dict(kind="Which tool?", front=t["when"], answer=t["title"], back=f"```\n{t['after'].strip()}\n```", place=dict(screen="learn", tool=t["id"]))
    for m in methods.values():
        if m["track"] == track:
            if m.get("time"):
                found[f"cost:{m['id']}"] = dict(kind="What does it cost?", front=f"{m['title']}: how much time, and how much memory?", back=f"Time `{m['time']}`, memory `{m['space']}`.", place=dict(screen="learn", method=m["id"]))
            found[f"trap:{m['id']}"] = dict(kind="What goes wrong?", front=f"{m['title']}: name a usual mistake.", back="\n".join(f"- {t}" for t in m["traps"]), place=dict(screen="learn", method=m["id"]))
    return found


def queue(db, track, methods, pages, theory=()):
    """The cards for today: first what is due, then a few new ones."""
    day = review.today()
    every = deck(db, track, methods, pages, theory)
    known = {r["id"]: r for r in db.execute("SELECT * FROM cards")}
    due = sorted((known[i]["due"], i) for i in every if i in known and known[i]["due"] <= day)
    begun = sum(known[i]["first"] == day for i in every if i in known)
    kinds = {}
    for i in every:
        if i not in known:
            kinds.setdefault(i.split(":")[0], []).append(i)
    # Take turns between the kinds, so that a day never has only one sort of question.
    fresh = [i for row in zip(*(ids + [None] * (max(map(len, kinds.values()), default=0) - len(ids)) for ids in kinds.values())) for i in row if i]
    ids = [i for _, i in due][:MOST] + fresh[:max(0, min(NEW - begun, MOST - len(due)))]
    return [dict(every[i], id=i, new=i not in known) for i in ids]


def add(app, store, theory):
    def every(db):
        return {i: c for track in ("python", "sql", "theory") for i, c in deck(db, track, app.state.methods, app.state.tools, theory).items()}

    @app.get("/api/theory")
    def subjects():
        with store.connect() as db:
            level = {r["id"].split(":")[1]: r["level"] for r in db.execute("SELECT id, level FROM cards WHERE id LIKE 'theory-%'")}
        return [dict(t, level=level.get(t["id"])) for t in theory]

    @app.get("/api/cards")
    def cards(track: Literal["python", "sql", "theory"] = "python"):
        with store.connect() as db:
            found = queue(db, track, app.state.methods, app.state.tools, theory)
            here = deck(db, track, app.state.methods, app.state.tools, theory)
            learned = sum(r["level"] >= 3 for r in db.execute("SELECT id, level FROM cards") if r["id"] in here)
        random.shuffle(found)
        return dict(cards=found, learned=learned)

    @app.post("/api/cards/{cid}")
    def grade(cid: str, body: Grade):
        day = review.today()
        with store.connect() as db:
            if cid not in every(db):
                raise HTTPException(404, "This card does not exist.")
            r = db.execute("SELECT * FROM cards WHERE id=?", (cid,)).fetchone()
            level = r["level"] if r else 0
            # A second click, or a card repeated in the same round, must not push it further away.
            first_today = not r or r["last"] != day
            if body.grade == "again":
                level, gap = 0, 0
            else:
                level = min(len(GAPS), level + 1) if body.grade == "good" and first_today else level
                gap = GAPS[max(0, level - 1)] if body.grade == "good" and first_today else 1
            due = (date.fromisoformat(day) + timedelta(gap)).isoformat()
            db.execute("INSERT INTO cards(id,level,due,first,last) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET level=excluded.level,due=excluded.due,last=excluded.last", (cid, level, due, day, day))
        return dict(due=due, level=level)
