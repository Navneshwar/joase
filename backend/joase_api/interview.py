"""Practice interviews: a few questions, a clock and no hints."""
from datetime import datetime, timedelta
import json
import random
import zlib
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field


class Plan(BaseModel):
    track: Literal["python", "sql"] = "python"
    level: Literal["easy", "medium", "hard", "mixed"] = "mixed"
    count: int = Field(2, ge=1, le=6)
    minutes: int = Field(45, ge=5, le=180)
    test: int | None = Field(None, ge=1)
    code: str | None = Field(None, max_length=60)


# No 0, 1, I, L, O or U: these are easily mixed up when somebody reads the code aloud.
SIGNS, OPEN, VERSION = "23456789ABCDEFGHJKMNPQRSTVWXYZ", 255, 1


def challenge(track, test, minutes, results):
    """A test and a result as a short code, so that a friend can try the same without any server. results: the minute of each solve, or None."""
    data = bytes([VERSION * 2 + (track == "sql"), test >> 8, test & 255, minutes, *(OPEN if r is None else min(r, 254) for r in results)])
    number, text = int.from_bytes(data + zlib.crc32(data).to_bytes(4, "big")[:2], "big"), ""
    for _ in range(15):
        number, sign = divmod(number, len(SIGNS))
        text = SIGNS[sign] + text
    return "-".join(text[i:i + 5] for i in (0, 5, 10))


def challenged(code):
    text = [c for c in code.upper() if c.isalnum()]
    number = 0
    try:
        for c in text:
            number = number * len(SIGNS) + SIGNS.index(c)
        data = number.to_bytes(9, "big")
    except (ValueError, OverflowError):
        data = b""
    if len(text) != 15 or not data or zlib.crc32(data[:7]).to_bytes(4, "big")[:2] != data[7:]:
        raise HTTPException(422, "This code is not right. Check it sign by sign.")
    if data[0] // 2 != VERSION:
        raise HTTPException(422, "Your friend has a newer JOASE. Press Update JOASE in Settings first.")
    return "sql" if data[0] % 2 else "python", data[1] * 256 + data[2], data[3], [None if r == OPEN else r for r in data[4:7]]


def verdict(mine, rival):
    """More solved questions win. With equally many, the last solve decides: whoever had it earlier."""
    score = lambda results: (sum(r is not None for r in results), -max((r for r in results if r is not None), default=0))
    return "won" if score(mine) > score(rival) else "lost" if score(mine) < score(rival) else "draw"


def now():
    return datetime.now().astimezone()


def running(db):
    """The questions of the interview that is going on: problem -> (interview, end)."""
    r = db.execute("SELECT * FROM interviews WHERE result IS NULL ORDER BY id DESC LIMIT 1").fetchone()
    end = r and datetime.fromisoformat(r["at"]) + timedelta(minutes=r["minutes"])
    return {pid: dict(id=r["id"], ends=end.isoformat()) for pid in json.loads(r["problems"])} if r and end > now() else {}


def real(db, day="%"):
    """How many finished interviews had at least one full test run. Opening one and closing it again proves nothing."""
    return db.execute("SELECT COUNT(*) FROM interviews i WHERE result IS NOT NULL AND i.at LIKE ? AND EXISTS(SELECT 1 FROM attempts a WHERE a.mode='submit' AND a.at BETWEEN i.at AND i.result)", (day + "%",)).fetchone()[0]


def keep_drafts(db, r):
    """Code written in an interview becomes the normal draft, but never replaces older code."""
    for pid, code in json.loads(r["drafts"]).items():
        db.execute("UPDATE progress SET code=? WHERE problem=? AND code IS NULL", (code, pid))


def close_old(db):
    """An interview ends with its time, even if the app was closed."""
    for r in db.execute("SELECT * FROM interviews WHERE result IS NULL").fetchall():
        end = datetime.fromisoformat(r["at"]) + timedelta(minutes=r["minutes"])
        if end < now():
            db.execute("UPDATE interviews SET result=? WHERE id=?", (end.isoformat(), r["id"]))
            keep_drafts(db, r)


def papers(problems, kept=()):
    """Test papers of one easy, one medium and one hard question. Together they hold every question at least once.
    The kept ones, from content/papers.json, never change their number. New questions get new papers behind them."""
    known = {p["id"] for p in problems}
    kept = [paper for paper in kept if known.issuperset(paper)]
    used = {pid for paper in kept for pid in paper}
    piles, fresh = [], []
    for level in ("easy", "medium", "hard"):
        pile = sorted(p["id"] for p in problems if p["difficulty"] == level)
        random.Random(level).shuffle(pile)
        new = [pid for pid in pile if pid not in used]
        fresh.append(len(new))
        piles.append(new + [pid for pid in pile if pid in used])
    if not all(piles):
        return []
    return kept + [[pile[i % len(pile)] for pile in piles] for i in range(max(fresh))]


def add(app, store, catalog, rows):
    def asked(track):
        return [p for p in catalog.problems.values() if p.get("asked") and p["topic"] in catalog.topics and catalog.topics[p["topic"]].get("track", "python") == track]

    @app.get("/api/tests")
    def tests(track: Literal["python", "sql"] = "python"):
        with store.connect() as db:
            close_old(db)
            best = {}
            for r in db.execute("SELECT * FROM interviews WHERE test IS NOT NULL AND track=? AND result IS NOT NULL", (track,)):
                best[r["test"]] = max(best.get(r["test"], 0), shown(db, r)["solved"])
        return dict(total=len(papers(asked(track), catalog.papers.get(track, ()))), best=best)

    def read(db, iid):
        r = db.execute("SELECT * FROM interviews WHERE id=?", (iid,)).fetchone()
        if r is None:
            raise HTTPException(404, "Interview not found.")
        return r

    def shown(db, r):
        ids = json.loads(r["problems"])
        start = datetime.fromisoformat(r["at"])
        end = start + timedelta(minutes=r["minutes"])
        # What is solved after the interview was finished does not count.
        last = min(end, datetime.fromisoformat(r["result"])) if r["result"] else end
        done = {}
        for a in db.execute("SELECT problem, at, passed FROM attempts WHERE mode='submit' ORDER BY id"):
            if a["problem"] in ids and start <= datetime.fromisoformat(a["at"]) <= last:
                one = done.setdefault(a["problem"], dict(tries=0, minute=None))
                if one["minute"] is None:
                    one["tries"] += 1
                    if a["passed"]:
                        one["minute"] = int((datetime.fromisoformat(a["at"]) - start).total_seconds() // 60) + 1
        results = [done.get(i, {}).get("minute") for i in ids]
        rival = json.loads(r["rival"]) if r["rival"] else None
        live = running(db)
        listed = rows(db, [catalog.problems[i] for i in ids if i in catalog.problems], r["result"] is None)
        return dict(id=r["id"], at=r["at"], ends=end.isoformat(), minutes=r["minutes"], finished=r["result"] is not None, test=r["test"], track=r["track"],
                    rival=rival, verdict=verdict(results, rival) if rival and r["result"] else None,
                    code=challenge(r["track"], r["test"], r["minutes"], results) if r["test"] and r["result"] and len(ids) == 3 else None,
                    solved=sum(d["minute"] is not None for d in done.values()),
                    problems=[dict(p, tries=done.get(p["id"], {}).get("tries", 0), minute=done.get(p["id"], {}).get("minute"), code=json.loads(r["drafts"]).get(p["id"]) if r["result"] and p["id"] not in live else None) for p in listed])

    @app.post("/api/interviews")
    def begin(plan: Plan):
        rival = None
        if plan.code:
            plan.track, plan.test, plan.minutes, rival = challenged(plan.code)
        pool = [p for p in asked(plan.track) if plan.level in ("mixed", p["difficulty"])]
        paper = None
        if plan.test:
            every_paper = papers(asked(plan.track), catalog.papers.get(plan.track, ()))
            if plan.test > len(every_paper):
                raise HTTPException(404, "Your friend has a newer JOASE with more tests. Press Update JOASE in Settings first." if rival else "There is no test with this number.")
            paper = every_paper[plan.test - 1]
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            close_old(db)
            # The answer to a challenge: this test is taken already, so only the two results are compared.
            taken = rival and db.execute("SELECT id FROM interviews WHERE result IS NOT NULL AND rival IS NULL AND test=? AND track=? AND minutes=? ORDER BY id DESC LIMIT 1", (plan.test, plan.track, plan.minutes)).fetchone()
            if taken:
                db.execute("UPDATE interviews SET rival=? WHERE id=?", (json.dumps(rival), taken["id"]))
                return shown(db, read(db, taken["id"]))
            if db.execute("SELECT 1 FROM interviews WHERE result IS NULL").fetchone():
                raise HTTPException(409, "An interview is still running. Finish it first.")
            solved = {r["problem"] for r in db.execute("SELECT problem FROM progress WHERE solved=1 OR help>0")}
            fresh = [p for p in pool if p["id"] not in solved]
            # New questions first, and each from another topic if possible.
            chosen = [catalog.problems[i] for i in paper or []]
            for p in [] if paper else random.sample(fresh, len(fresh)) + random.sample(pool, len(pool)):
                if p not in chosen and (len(pool) < 40 or p["topic"] not in {c["topic"] for c in chosen}):
                    chosen.append(p)
                if len(chosen) == plan.count:
                    break
            if not chosen:
                raise HTTPException(404, "There are no questions of this kind.")
            chosen.sort(key=lambda p: ("easy", "medium", "hard").index(p["difficulty"]))
            after = db.execute("SELECT COALESCE(MAX(id),0) FROM attempts").fetchone()[0]
            iid = db.execute("INSERT INTO interviews(at,minutes,problems,after,test,track,rival) VALUES(?,?,?,?,?,?,?)",
                             (now().isoformat(), plan.minutes, json.dumps([p["id"] for p in chosen]), after, plan.test, plan.track, rival and json.dumps(rival))).lastrowid
            return shown(db, read(db, iid))

    @app.get("/api/interviews")
    def every():
        with store.connect() as db:
            close_old(db)
            return [shown(db, r) for r in db.execute("SELECT * FROM interviews ORDER BY id DESC LIMIT 20").fetchall()]

    @app.post("/api/interviews/{iid}/finish")
    def finish(iid: int):
        with store.connect() as db:
            r = read(db, iid)
            if r["result"] is None:
                end = datetime.fromisoformat(r["at"]) + timedelta(minutes=r["minutes"])
                db.execute("UPDATE interviews SET result=? WHERE id=?", (min(now(), end).isoformat(), iid))
                keep_drafts(db, r)
            return shown(db, read(db, iid))
