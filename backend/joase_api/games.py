"""Training games on the real solutions: break buggy code, rebuild a solution, guess the cost. And a race against the model solution."""
import ast
from collections import defaultdict
import json
import random
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import content, custom, interview, memory, review, rules, runner
from .db import progress

COSTS = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"]
GAMES = ("bug", "build", "cost", "computer")


class Break(BaseModel):
    name: str
    input: str = Field(max_length=5000)


class Fix(BaseModel):
    code: str = Field(max_length=50000)


class GiveUp(BaseModel):
    game: Literal["bug", "build"]
    name: str = ""
    broken: bool = False  # the bug was found already, only the repair is given up


class Guess(BaseModel):
    picked: str


class Score(BaseModel):
    game: Literal["computer"]
    problem: str = Field(max_length=100)
    won: bool


def quiet(code):
    """Without its comments, buggy code does not explain itself."""
    return "\n".join(line for line in code.splitlines() if not line.strip().startswith("#")).strip() + "\n"


def breakable(p):
    """Bugs that a short typed input can show. A bug that only makes the code slow cannot be typed."""
    good = []
    for name in p.get("bugs", {}):
        sign = p.get("signs", {}).get(name, {}).get("submit")
        if sign and sign[1] in ("wrong_answer", "error") and len(json.dumps(sign[2])) <= 160:
            good.append(name)
    return good


def pieces(p):
    """The lines of the solution to put in order, and the lines above them that stay where they are."""
    lines = [line for line in p["solution"].splitlines() if line.strip() and not line.strip().startswith(("#", "--"))]
    if p.get("tables"):
        return [], [line.strip() for line in lines]
    tree = ast.parse("\n".join(lines))
    fn = next((n for c in tree.body if isinstance(c, ast.ClassDef) for n in c.body if isinstance(n, ast.FunctionDef) and n.name == p["function"]), None)
    # One statement spread over several lines makes pieces that nobody can place.
    split = any(isinstance(n, ast.stmt) and not hasattr(n, "body") and n.end_lineno != n.lineno for n in ast.walk(tree))
    if fn is None or split or len(tree.body) != 1 or len(tree.body[0].body) != 1:
        return [], []
    return lines[:fn.lineno], [line[8:] for line in lines[fn.lineno:]]


def add(app, store, catalog, problem, free_now):
    pools = {}

    def pool(game, track):
        """Worked out once: which questions suit which game."""
        if (game, track) not in pools:
            known = [p for p in catalog.problems.values() if p.get("asked") and bool(p.get("tables")) == (track == "sql")]
            fits = dict(bug=lambda p: not p.get("tables") and breakable(p), build=lambda p: 4 <= len(pieces(p)[1]) <= 14, cost=lambda p: p.get("time") in COSTS and not p.get("tables") and not (p["time"] == "O(n²)" and nested(p)))[game]
            pools[game, track] = [p["id"] for p in known if fits(p)]
        return pools[game, track]

    def pick(game, track, level, ids=None):
        with store.connect() as db:
            won = {r["problem"] for r in db.execute("SELECT problem FROM training WHERE game=? AND won=1", (game,))}
            held = interview.running(db)
        ids = [i for i in (ids or pool(game, track)) if (level == "any" or catalog.problems[i]["difficulty"] == level) and i not in held]
        if not ids:
            raise HTTPException(404, "There is no question for this game at this level.")
        return catalog.problems[random.choice([i for i in ids if i not in won] or ids)]

    def note(game, pid, won):
        with store.connect() as db:
            db.execute("INSERT INTO training(game,problem,won,day) VALUES(?,?,?,?)", (game, pid, won, review.today()))

    def open_solution(p):
        """Seeing the answer in a game counts like opening the solution."""
        with store.connect() as db:
            r = progress(db, p["id"])
            if r["help"] < 4 and not r["solved"]:
                db.execute("UPDATE progress SET help=4,revealed=? WHERE problem=?", (review.today(), p["id"]))

    def about(p):
        return dict(problem=p["id"], title=p["title"], asked=p.get("asked"), difficulty=p["difficulty"], statement=p["statement"], examples=p["examples"], params=p["params"],
                    constraints=p.get("constraints", []), tables=p.get("tables"), columns=p.get("columns"), kinds=p.get("kinds"))

    def limits(p):
        return p["compare"], p.get("kinds"), p.get("nodes_out", False), p.get("tables"), p.get("after")

    def styled(p, name):
        return quiet(content.styled(p, p["bugs"][name])[0])

    @app.get("/api/training")
    def scores():
        with store.connect() as db:
            rows = {r["game"]: r for r in db.execute("SELECT game, COUNT(*) AS played, SUM(won) AS won FROM training GROUP BY game")}
        return {g: dict(played=rows[g]["played"], won=rows[g]["won"]) if g in rows else dict(played=0, won=0) for g in GAMES}

    @app.post("/api/training")
    def score(body: Score):
        note(body.game, body.problem, body.won)
        return dict(ok=True)

    @app.get("/api/training/bug")
    def bug(level: Literal["easy", "medium", "hard"] = "easy", problem_id: str | None = None):
        p = free_now(problem_id) if problem_id else pick("bug", "python", level)
        names = breakable(p) if not p.get("tables") else []
        if not names:
            raise HTTPException(404, "This question has no bug to hunt.")
        name = random.choice(names)
        return dict(about(p), name=name, code=styled(p, name))

    def hunted(pid, name):
        p = free_now(pid)
        if p.get("tables") or name not in breakable(p):
            raise HTTPException(404, "This bug does not exist.")
        return p

    @app.post("/api/training/bug/{pid}/break")
    async def try_break(pid: str, body: Break):
        p = hunted(pid, body.name)
        try:
            args = custom.read_input(body.input, p["params"])
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        if reason := rules.objection(p, args):
            raise HTTPException(422, reason)
        right, failed, _ = await run_in_threadpool(runner.answer, p["solution"], p["function"], args, *limits(p))
        # Questions that promise an answer have none for a broken input.
        if failed or (right is None and all(t["expected"] is not None for t in p["tests"])):
            raise HTTPException(422, "The question does not allow this input: the correct solution finds no answer either.")
        r = await run_in_threadpool(runner.execute, styled(p, body.name), p["function"], [dict(args=args, expected=right)], *limits(p))
        broken = not r["passed"]
        if broken:
            note("bug", pid, True)
        f = r["failure"] or {}
        return dict(broken=broken, expected=right, actual=f.get("actual") if broken else right, error=f.get("error") if f.get("kind") not in (None, "wrong_answer") else None,
                    kind=memory.TITLES[p["bugs_kind"][body.name]] if broken else None)

    @app.post("/api/training/bug/{pid}/fix")
    async def fix(pid: str, body: Fix):
        p = free_now(pid)
        r = await run_in_threadpool(runner.execute, body.code, p["function"], p["tests"], *limits(p))
        if r["passed"]:
            open_solution(p)
        return dict(passed=r["passed"], tests_passed=r["tests_passed"], tests_total=r["tests_total"], failure=r["failure"])

    @app.get("/api/training/build")
    def build(track: Literal["python", "sql"] = "python", level: Literal["easy", "medium", "hard"] = "easy", problem_id: str | None = None):
        p = free_now(problem_id) if problem_id else pick("build", track, level)
        head, body = pieces(p) if p["solution"] else ([], [])
        if len(body) < 2:
            raise HTTPException(404, "The solution of this question cannot be cut into pieces.")
        mixed = [line.strip() for line in body]
        while mixed == [line.strip() for line in body] and len(set(mixed)) > 1:
            random.shuffle(mixed)
        return dict(about(p), head=head, pieces=mixed)

    @app.post("/api/training/build/{pid}")
    async def check_build(pid: str, body: Fix):
        """Any order that passes every test is right."""
        p = free_now(pid)
        r = await run_in_threadpool(runner.execute, body.code, p["function"], p["tests"], *limits(p))
        if r["passed"]:
            note("build", pid, True)
            open_solution(p)
        return dict(passed=r["passed"], tests_passed=r["tests_passed"], tests_total=r["tests_total"], failure=r["failure"])

    @app.post("/api/training/{pid}/give-up")
    def give_up(pid: str, body: GiveUp):
        p = hunted(pid, body.name) if body.game == "bug" else free_now(pid)
        if not p["solution"]:
            raise HTTPException(404, "There is no solution to show.")
        if not body.broken:
            note(body.game, pid, False)
        open_solution(p)
        return dict(solution=p["solution"], input=p["signs"][body.name]["submit"][2] if body.game == "bug" else None, kind=memory.TITLES[p["bugs_kind"][body.name]] if body.game == "bug" else None)

    @app.get("/api/training/cost")
    def cost():
        groups = defaultdict(list)
        for pid in pool("cost", "python"):
            groups[catalog.problems[pid]["time"]].append(pid)
        # Most solutions are O(n). Choosing the cost first keeps the game from being guessed.
        p = pick("cost", "python", "any", groups[random.choice(sorted(groups))])
        return dict(problem=p["id"], code=quiet(p["solution"]), options=COSTS)

    @app.post("/api/training/cost/{pid}")
    async def check_cost(pid: str, body: Guess):
        p = free_now(pid)
        if p.get("time") not in COSTS or body.picked not in COSTS:
            raise HTTPException(404, "This question is not part of the game.")
        right = body.picked == p["time"]
        note("cost", pid, right)
        open_solution(p)  # its code was on the screen, and now its name is too
        rows = await run_in_threadpool(race, p, p["solution"])
        return dict(right=right, time=p["time"], space=p.get("space"), title=p["title"], measured=[dict(size=r["size"], number=r["number"], steps=r["model"]) for r in rows])

    def race(p, code):
        """How many lines both programs run on the same tests, from small inputs to large ones."""
        # A question such as "how many primes below n" holds one value whatever its size, so there the number itself counts.
        number = all(type(v) is int for t in p["tests"] for v in t["args"])
        sizes = {}
        for t in p["tests"]:
            size = max(map(abs, t["args"])) if number else weight(t["args"])
            if size <= 5000:
                sizes[size] = t["args"]
        chosen = sorted(sizes)
        if len(chosen) > 8:
            chosen = [chosen[round(i * (len(chosen) - 1) / 7)] for i in range(8)]
        inputs = [sizes[s] for s in chosen]
        count = lambda text: runner.count(text, p["function"], inputs, p.get("kinds"))
        theirs = count(p["solution"])
        mine = theirs if code == p["solution"] else count(code)
        return [dict(size=s, number=number, mine=a, model=b) for s, a, b in zip(chosen, mine, theirs)]

    @app.post("/api/problems/{pid}/race")
    async def run_race(pid: str, body: Fix):
        p = free_now(pid)
        with store.connect() as db:
            r = progress(db, pid)
        if not (r["solved"] or r["help"] == 4):
            raise HTTPException(409, "Solve the problem first. Then you can race the model solution.")
        if p.get("tables") or not p["solution"] or p.get("kinds") == "design":
            raise HTTPException(409, "The race works for Python questions with a model solution.")
        tested = await run_in_threadpool(runner.execute, body.code, p["function"], p["tests"], *limits(p))
        # Slow code may race. That is when the race teaches most.
        if not tested["passed"] and tested["failure"]["kind"] != "timeout":
            raise HTTPException(422, "Wrong code can be very fast. Pass all tests first, then race.")
        rows = await run_in_threadpool(race, p, body.code)
        return rows


def nested(p):
    """With a grid, n usually means its side and not the size of the input."""
    return any(isinstance(v, list) and any(isinstance(x, list) for x in v) for t in p["tests"] for v in t["args"])


def weight(v):
    """The size of an input: how many values and letters it holds."""
    if isinstance(v, list):
        return sum(map(weight, v))
    return len(v) if isinstance(v, str) else 1
