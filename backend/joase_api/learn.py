"""Everything around the problems: method pages, the question list, the quiz, progress and the help desk."""
import asyncio
from collections import Counter
from datetime import date, timedelta
import json
import math
from pathlib import Path
import random
import re
from typing import Literal

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import ai, content, custom, memory, review, runner
from .db import progress, settings


class Try(BaseModel):
    code: str
    input: str = Field(max_length=20000)


class Remark(BaseModel):
    text: str = Field(max_length=20000)


class Pick(BaseModel):
    problem: str
    picked: str


class Question(BaseModel):
    text: str = Field(min_length=2, max_length=1000)


def limits(p):
    return p.get("kinds"), p.get("nodes_out", False), p.get("tables"), p.get("after")


def smallest(p):
    """The shown example that is quickest to watch, but not an empty one."""
    shown = [c["args"] for c in p["tests"] if c["visible"]]
    return min(shown, key=lambda args: (len(json.dumps(args)) < 8, len(json.dumps(args))))


def show_idea(p):
    """Plays the model solution on a shown example, the shortest one in which something happens."""
    best = None
    for args in sorted((c["args"] for c in p["tests"] if c["visible"]), key=lambda args: len(json.dumps(args))):
        shown = runner.replay(p["solution"], p["function"], args, p.get("kinds"), p.get("tables"), p.get("after"))
        size = len(shown.get("steps") or shown.get("stages") or [])
        if best is None or (size > best[0] and not shown.get("truncated")):
            best = size, shown
        if size > 5 and not shown.get("truncated"):
            break
    return best[1]


def words(text):
    return [w for w in re.findall(r"[a-z0-9_]+", text.lower()) if w not in SMALL]


SMALL = set("a an the is are do does i to of in on for and or it my me how what why when with can you this that be if from as at by".split())


class Desk:
    """Finds help pages by their words. Rare words count more."""
    # shortcut: exact words with a common ending removed, upgrade to embeddings when pages reach a few thousand
    def __init__(self, pages):
        self.pages = pages
        self.bags = [Counter(self.stem(w) for w in words(" ".join([p["title"]] * 4 + [" ".join(p.get("words", []))] * 3 + [p["body"]]))) for p in pages]
        self.seen = Counter(w for bag in self.bags for w in bag)

    @staticmethod
    def stem(w):
        return re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w

    def find(self, text, limit=4):
        asked = {self.stem(w) for w in words(text)}
        found = []
        for page, bag in zip(self.pages, self.bags):
            score = sum(math.log(1 + len(self.pages) / self.seen[w]) * bag[w] / (bag[w] + 1.5) for w in asked if w in bag)
            if score > 0:
                found.append((score, page))
        return [p for _, p in sorted(found, key=lambda x: -x[0])[:limit]]


def practised(db):
    """Runs and really solved problems for each day."""
    days = {r["day"]: dict(runs=r["runs"], solved=r["solved"]) for r in db.execute(
        "SELECT day, COUNT(*) AS runs, COUNT(DISTINCT CASE WHEN counted THEN problem END) AS solved FROM attempts GROUP BY day")}
    # Examples that passed, games and quizzes are practice too.
    for r in db.execute("SELECT day, SUM(n) AS n FROM (SELECT day, runs AS n FROM activity UNION ALL SELECT day, 1 FROM training UNION ALL SELECT day, 1 FROM quiz) GROUP BY day"):
        days.setdefault(r["day"], dict(runs=0, solved=0))["runs"] += r["n"]
    return days


def streak(days):
    now = date.fromisoformat(review.today())
    # Today may still be empty without breaking the row.
    if now.isoformat() not in days:
        now -= timedelta(1)
    count = 0
    while now.isoformat() in days:
        count += 1
        now -= timedelta(1)
    return count


def add(app, store, catalog, problem, rows, free_now):
    root = Path(catalog.root)
    methods = {}
    for t in catalog.topics.values():
        path = root/"methods"/f"{t['id']}.json"
        for m in json.loads(path.read_text(encoding="utf8")) if path.exists() else []:
            methods[m["id"]] = dict(m, topic=t["id"], track=t.get("track", "python"))
    pages = [p for path in sorted((root/"help").glob("*.json")) for p in json.loads(path.read_text(encoding="utf8"))]
    desk = Desk([*pages, *(dict(id=m["id"], title=m["title"], group="Methods", method=True, words=m["signs"],
                                body=" ".join([m["idea"], *m["steps"], *m["traps"]])) for m in methods.values()),
                 *(dict(id=t["id"], title=t["q"], group=t["subject"], theory=True, words=[], body=t["a"]) for t in catalog.theory)])
    app.state.methods = methods

    def belongs(p, track):
        return p["topic"] in catalog.topics and catalog.topics[p["topic"]].get("track", "python") == track

    @app.get("/api/library")
    def library():
        with store.connect() as db:
            every = rows(db, [p for p in catalog.problems.values() if p.get("method")])
        total, solved = Counter(r["method"] for r in every), Counter(r["method"] for r in every if r["solved"])
        return [dict(id=t["id"], title=t["title"], track=t.get("track", "python"),
                     methods=[dict(id=m["id"], title=m["title"], idea=m["idea"], total=total[m["id"]], solved=solved[m["id"]]) for m in methods.values() if m["topic"] == t["id"]])
                for t in catalog.topics.values()]

    @app.get("/api/methods/{mid}")
    def method(mid: str):
        if mid not in methods:
            raise HTTPException(404, "Method not found.")
        with store.connect() as db:
            return dict(methods[mid], topic_title=catalog.topics[methods[mid]["topic"]]["title"],
                        problems=rows(db, [p for p in catalog.problems.values() if p.get("method") == mid]))

    @app.get("/api/lists")
    def study_lists():
        return [dict(id=x["id"], title=x["title"], track=x["track"]) for x in catalog.lists]

    @app.get("/api/problems")
    def every_problem():
        with store.connect() as db:
            return rows(db, [p for p in catalog.problems.values() if p["topic"] != custom.TOPIC])

    def opened(db, p):
        r = progress(db, p["id"])
        return bool(r["solved"] or r["help"] == 4)

    @app.post("/api/problems/{pid}/watch")
    def watch(pid: str):
        """Plays the method on an example. The code itself stays hidden until the solution is open."""
        p = free_now(pid)
        if not p["solution"]:
            raise HTTPException(409, "There is no model solution to watch for this problem.")
        with store.connect() as db:
            free = opened(db, p)
            if not free and progress(db, pid)["help"] < 3:
                raise HTTPException(409, "Open the third hint first. Then you can watch the idea move.")
        shown = show_idea(p)
        if not free:
            for stage in shown.get("stages", []):
                stage["sql"] = ""
        return dict(shown, code=p["solution"] if free else None)

    @app.post("/api/problems/{pid}/try")
    async def own_input(pid: str, body: Try):
        """Runs the code on an input the learner makes up, and says what the right answer is."""
        p = problem(pid)
        if p.get("tables"):
            raise HTTPException(409, "Your own input works for Python problems only.")
        try:
            args = custom.read_input(body.input, p["params"])
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        actual, failure, printed = await run_in_threadpool(runner.answer, body.code, p["function"], args, p["compare"], *limits(p))
        expected = broken = None
        if p["solution"]:
            expected, broken, _ = await run_in_threadpool(runner.answer, p["solution"], p["function"], args, p["compare"], *limits(p))
        # An input that breaks the rules of the problem can break the model solution too.
        return dict(actual=actual, failure=failure, stdout=printed, known=bool(p["solution"]) and not broken, expected=expected)

    @app.get("/api/problems/{pid}/more")
    def more(pid: str):
        """After the solve: other ways to the same answer, and where to use the idea next."""
        p = free_now(pid)
        with store.connect() as db:
            if not opened(db, p):
                raise HTTPException(409, "Solve the problem first.")
            near = rows(db, [q for q in catalog.problems.values() if q["topic"] == p["topic"] and p["topic"] in catalog.topics and q["id"] != pid and q.get("asked")])
        known = catalog.another.get(pid, dict(model=[], ways=[]))
        ways = [dict(code=w["code"] if p.get("tables") else content.styled(p, w["code"])[0], slow=w["slow"], new=[u for u in w["uses"] if u not in known["model"]], gone=[u for u in known["model"] if u not in w["uses"]]) for w in known["ways"]]
        # The same level or one above, new ones first.
        level = content.LEVELS.index(p["difficulty"]) if p["difficulty"] in content.LEVELS else 0
        near = sorted((r for r in near if r["status"] in ("new", "tried")), key=lambda r: (r["method"] != p.get("method"), abs(content.LEVELS.index(r["difficulty"]) - level - .4), r["status"] != "new"))
        return dict(ways=ways, similar=near[:3])

    @app.get("/api/problems/{pid}/history")
    def history(pid: str):
        free_now(pid)
        with store.connect() as db:
            return [dict(id=r["id"], at=r["at"], passed=bool(r["passed"]), code=r["code"], ms=r["ms"], label=memory.TITLES.get(r["label"]))
                    for r in db.execute("SELECT * FROM attempts WHERE problem=? AND mode='submit' AND old=0 ORDER BY id DESC LIMIT 30", (pid,))]

    @app.put("/api/problems/{pid}/remark")
    def remark(pid: str, body: Remark):
        problem(pid)
        with store.connect() as db:
            db.execute("INSERT INTO remarks(problem,text) VALUES(?,?) ON CONFLICT(problem) DO UPDATE SET text=excluded.text", (pid, body.text))
        return dict(ok=True)

    @app.get("/api/quiz")
    def quiz(track: Literal["python", "sql"] = "python"):
        """One question text and four methods. Recognising the method is half of an interview."""
        pool = [p for p in catalog.problems.values() if p.get("asked") and belongs(p, track) and p.get("method") in methods]
        if not pool:
            raise HTTPException(404, "There are no questions for this quiz.")
        with store.connect() as db:
            known = {r["problem"] for r in db.execute("SELECT problem FROM quiz WHERE correct=1")}
        p = random.choice([p for p in pool if p["id"] not in known] or pool)
        near = [m for m in methods.values() if m["topic"] == p["topic"] and m["id"] != p["method"]]
        far = [m for m in methods.values() if m["track"] == track and m["topic"] != p["topic"]]
        choice = random.sample(near, min(1, len(near)))
        choice += random.sample(far, min(3 - len(choice), len(far))) + [methods[p["method"]]]
        random.shuffle(choice)
        return dict(problem=p["id"], statement=p["statement"], examples=p["examples"], params=p["params"], tables=p.get("tables"), columns=p.get("columns"),
                    options=[dict(id=m["id"], title=m["title"]) for m in choice])

    @app.post("/api/quiz")
    def check(body: Pick):
        p = problem(body.problem)
        if p.get("method") not in methods:
            raise HTTPException(404, "This problem is not part of the quiz.")
        right = body.picked == p["method"]
        with store.connect() as db:
            db.execute("INSERT INTO quiz(problem,picked,correct,day) VALUES(?,?,?,?)", (p["id"], body.picked, right, review.today()))
        m = methods[p["method"]]
        return dict(right=right, method=m["id"], title=m["title"], idea=m["idea"], signs=m["signs"], problem_title=p["title"])

    @app.get("/api/progress")
    def overview():
        with store.connect() as db:
            every = rows(db, [p for p in catalog.problems.values()])
            days = practised(db)
            picks = db.execute("SELECT COUNT(*) AS n, COALESCE(SUM(correct),0) AS good FROM quiz").fetchone()
            held = db.execute("SELECT COUNT(*) FROM interviews WHERE result IS NOT NULL").fetchone()[0]
        first = (date.fromisoformat(review.today()) - timedelta(181)).isoformat()
        weak = Counter()
        for r in every:
            if r["method"] and r["status"] in ("tried", "due"):
                weak[r["method"]] += 1
        return dict(streak=streak(days), today=days.get(review.today(), dict(runs=0, solved=0)), days={d: v for d, v in days.items() if d >= first}, end=review.today(),
                    levels=[dict(level=x, total=sum(r["difficulty"] == x for r in every), solved=sum(r["difficulty"] == x and r["solved"] for r in every)) for x in ("easy", "medium", "hard")],
                    quiz=dict(asked=picks["n"], right=picks["good"]), interviews=held,
                    weak=[dict(id=k, title=methods[k]["title"], open=n) for k, n in weak.most_common(3) if k in methods])

    @app.get("/api/help")
    def help_pages():
        return pages

    @app.get("/api/help/find")
    def find(q: str):
        return [dict(id=p["id"], title=p["title"], method=bool(p.get("method")), theory=bool(p.get("theory"))) for p in desk.find(q[:300], 8)]

    @app.post("/api/help/ask")
    async def ask(body: Question):
        found = desk.find(body.text)
        sources = [dict(id=p["id"], title=p["title"], method=bool(p.get("method")), theory=bool(p.get("theory"))) for p in found]
        with store.connect() as db:
            cfg = settings(db)
        if cfg["ai"] and cfg["chat_model"]:
            prompt = dict(task="You help a beginner who practises coding interviews with Python and SQLite. Answer the question in at most six short sentences with simple words. "
                               "Add one tiny code example if it helps, in a ``` block. Use the pages if they fit. If the question is about SQL, the example is only an SQL query without Python. Do not solve a whole interview question.",
                          pages=[f"{p['title']}: {p['body'][:900]}" for p in found[:3]], question=body.text)
            try:
                text = await asyncio.wait_for(ai.chat(cfg["chat_model"], json.dumps(prompt), length=420, budget=40), 40)
                return dict(text=text.strip(), sources=sources, ai=True)
            except (httpx.HTTPError, ValueError, KeyError, TypeError, TimeoutError):
                pass
        text = "The AI is not available, but these pages may help." if sources else "I found no page for this. Try other words."
        return dict(text=text, sources=sources, ai=False)
