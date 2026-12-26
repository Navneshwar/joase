"""Pro tools: what professionals write instead of a long loop. Lessons, a rewrite exercise, and advice on the learner's own code."""
import ast
import json
from pathlib import Path
import re

from fastapi import HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import review, runner

SALES = [dict(name="Sale", columns=[["id", "INTEGER"], ["day", "TEXT"], ["shop", "TEXT"], ["item", "TEXT"], ["price", "INTEGER"], ["discount", "INTEGER"]])]
ROWS = {"Sale": [[1, "2026-01-02", "North", "lamp", 60, 5], [2, "2026-01-03", "South", "chair", 45, None], [3, "2026-01-05", "North", "desk", 120, None],
                 [4, "2026-01-06", "West", "cup", 8, 1], [5, "2026-01-08", "South", "sofa", 45, None], [6, "2026-01-09", "West", "plate", 12, 2], [7, "2026-01-11", "North", "rug", 120, 10]]}
FEW = {"Sale": ROWS["Sale"][:3]}
# How a tool looks in the model solutions. This finds the questions to practise it on.
LOOKS = {"lambda": r"\blambda\b", "sort-key": r"key=lambda [\w, ]+: \(", "min-max-key": r"\b(min|max)\(.*key=", "any-all": r"\b(any|all)\(", "sum-generator": r"\bsum\(.* for ", "enumerate": r"\benumerate\(",
         "zip": r"\bzip\((?!\*)", "zip-star": r"\bzip\(\*", "unpacking": r"^\s*\w+, \*?\w+ = |\*\w+, \w+ = ", "list-comprehension": r"= \[.+ for .+ in |return \[.+ for .+ in ", "dict-comprehension": r"\{[^{}]+: [^{}]+ for ",
         "conditional": r" if .+ else ", "join": r"\.join\(", "slices": r"\[[^\[\]]*:[^\[\]]*\]", "truthy": r"\bif not \w+:|\bwhile \w+:", "counter": r"\bCounter\(", "defaultdict": r"\bdefaultdict\(", "sets": r"\bset\(", "deque": r"\bdeque\(",
         "heapq": r"\b(heappush|heappop|heapify|nlargest|nsmallest)\b", "bisect": r"\bbisect\w*\(", "cache": r"@(functools\.)?(lru_)?cache", "accumulate": r"\baccumulate\(", "itertools": r"\b(combinations|permutations|product)\(", "groupby": r"\bgroupby\(", "walrus": r":=",
         "sql-case": r"\bCASE\b", "sql-cte": r"^\s*WITH\b", "sql-row-number": r"\b(ROW_NUMBER|RANK|DENSE_RANK)\(", "sql-lag": r"\b(LAG|LEAD)\(", "sql-running": r"\bSUM\([^)]*\)\s*OVER", "sql-coalesce": r"\b(COALESCE|IFNULL)\(", "sql-exists": r"\bEXISTS\b"}

# No model solution uses these, but the questions here can be solved with them.
HELPS = {"cache": ("topic", "dynamic-programming"), "accumulate": ("method", "prefix-sum"), "itertools": ("topic", "backtracking"), "sql-lag": ("method", "gaps-and-islands")}


class Code(BaseModel):
    code: str = Field(max_length=50000)


def used(code):
    """The kinds of syntax and the names in this code."""
    found = set()
    for n in ast.walk(ast.parse(code)):
        found |= {type(n).__name__, getattr(n, "id", ""), getattr(n, "attr", ""), getattr(n, "arg", None) or ""}
    return found


def lacking(tool, code):
    """The needed parts that are not in this code. A | stands between ways that are equally good."""
    names = used(code)
    return [w for w in tool["needs"] if not names & set(w.split("|"))]


def is_name(n, name=None):
    return isinstance(n, ast.Name) and (name is None or n.id == name)


def calls(n, name):
    return isinstance(n, ast.Call) and is_name(n.func, name)


def advice(code):
    """Places in working code where a professional would reach for a tool. Only patterns that are certain."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    found = {}

    def tip(tool, n):
        found.setdefault(tool, n.lineno)
    for n in ast.walk(tree):
        for body in (b for b in (getattr(n, "body", None), getattr(n, "orelse", None)) if isinstance(b, list)):
            for one, two in zip(body, body[1:]):
                # total = 0, then a loop that only adds
                if isinstance(one, ast.Assign) and isinstance(two, ast.For) and len(two.body) == 1 and not two.orelse:
                    inner = two.body[0]
                    if isinstance(inner, ast.If) and len(inner.body) == 1 and not inner.orelse:
                        inner = inner.body[0]
                    start = one.targets[0]
                    # A loop that also reads the value it builds cannot become one expression.
                    alone = is_name(start) and sum(is_name(x, start.id) for x in ast.walk(two)) == 1
                    if alone and isinstance(inner, ast.AugAssign) and isinstance(inner.op, ast.Add) and is_name(start) and is_name(inner.target, start.id) and isinstance(one.value, ast.Constant):
                        if one.value.value == 0:
                            tip("sum-generator", two)
                        elif one.value.value == "":
                            tip("join", two)
                    if alone and isinstance(one.value, ast.List) and not one.value.elts and isinstance(inner, ast.Expr) and isinstance(inner.value, ast.Call) and isinstance(inner.value.func, ast.Attribute) and inner.value.func.attr == "append" and is_name(start) and is_name(inner.value.func.value, start.id):
                        tip("list-comprehension", two)
                # for ...: if ...: return True, then return False
                if isinstance(one, ast.For) and isinstance(two, ast.Return) and len(one.body) == 1 and isinstance(one.body[0], ast.If) and not one.body[0].orelse and len(one.body[0].body) == 1:
                    inside = one.body[0].body[0]
                    if isinstance(inside, ast.Return) and all(isinstance(r.value, ast.Constant) and isinstance(r.value.value, bool) for r in (inside, two)) and inside.value.value != two.value.value:
                        tip("any-all", one)
            for a, b, c in zip(body, body[1:], body[2:]):
                # t = a, a = b, b = t
                if all(isinstance(x, ast.Assign) and len(x.targets) == 1 for x in (a, b, c)) and is_name(a.targets[0]) and is_name(c.value, a.targets[0].id) and ast.unparse(a.value) == ast.unparse(b.targets[0]) and ast.unparse(b.value) == ast.unparse(c.targets[0]):
                    tip("unpacking", a)
        if isinstance(n, ast.For) and calls(n.iter, "range") and len(n.iter.args) == 1 and calls(n.iter.args[0], "len") and is_name(n.target) and n.iter.args[0].args:
            items, i = ast.unparse(n.iter.args[0].args[0]), n.target.id
            spots = [s for b in n.body for s in ast.walk(b) if isinstance(s, ast.Subscript) and is_name(s.slice, i)]
            if any(ast.unparse(s.value) == items and isinstance(s.ctx, ast.Load) for s in spots) and not any(isinstance(s.ctx, ast.Store) for s in spots):
                tip("zip" if len({ast.unparse(s.value) for s in spots}) > 1 else "enumerate", n)
        if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and len(n.test.ops) == 1:
            op, key, box = n.test.ops[0], ast.unparse(n.test.left), ast.unparse(n.test.comparators[0])
            first = n.body[0]
            if isinstance(op, ast.NotIn) and isinstance(first, ast.Assign) and ast.unparse(first.targets[0]) == f"{box}[{key}]" and ast.unparse(first.value) in ("[]", "set()"):
                tip("defaultdict", n)
            if isinstance(op, ast.In) and isinstance(first, ast.AugAssign) and ast.unparse(first) == f"{box}[{key}] += 1" and n.orelse and ast.unparse(n.orelse[0]) == f"{box}[{key}] = 1":
                tip("counter", n)
            if len(n.body) == 1 and isinstance(first, ast.Assign) and is_name(first.targets[0]) and isinstance(op, (ast.Gt, ast.Lt)) and not n.orelse and {ast.unparse(first.targets[0]), ast.unparse(first.value)} == {key, box}:
                tip("min-max-key", n)
        if isinstance(n, ast.Assign) and re.fullmatch(r"(.+)\[(.+)\] = \1\.get\(\2, 0\) \+ 1", ast.unparse(n)):
            tip("counter", n)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and ((n.func.attr == "pop" and len(n.args) == 1) or (n.func.attr == "insert" and len(n.args) == 2)) and isinstance(n.args[0], ast.Constant) and n.args[0].value == 0:
            tip("deque", n)
        if isinstance(n, ast.If) and len(n.body) == len(n.orelse) == 1 and isinstance(n.body[0], ast.Assign) and isinstance(n.orelse[0], ast.Assign) and ast.unparse(n.body[0].targets[0]) == ast.unparse(n.orelse[0].targets[0]) and len(ast.unparse(n)) < 110:
            tip("conditional", n)
        if isinstance(n, (ast.If, ast.While)) and isinstance(n.test, ast.Compare) and calls(n.test.left, "len") and isinstance(n.test.comparators[0], ast.Constant) and n.test.comparators[0].value == 0:
            tip("truthy", n)
    return [dict(tool=k, line=line) for k, line in sorted(found.items(), key=lambda x: x[1])]


def result(tool, code, args):
    if tool["track"] == "sql":
        return runner.answer(code, "", [args], "rows", None, False, SALES)
    return runner.answer(code, tool["function"], args)


def add(app, store, catalog, problem, rows):
    path = Path(catalog.root)/"tools.json"
    every = {t["id"]: t for t in json.loads(path.read_text(encoding="utf8"))} if path.exists() else {}
    app.state.tools = every

    def find(tid):
        if tid not in every:
            raise HTTPException(404, "This page does not exist.")
        return every[tid]

    def known(db):
        return {r["problem"] for r in db.execute("SELECT DISTINCT problem FROM training WHERE game='tool' AND won=1")}

    @app.get("/api/tools")
    def shelf():
        with store.connect() as db:
            done = known(db)
        return [dict({k: t[k] for k in ("id", "title", "track", "group", "when")}, done=t["id"] in done) for t in every.values()]

    @app.get("/api/tools/{tid}")
    def page(tid: str):
        t, look = find(tid), re.compile(LOOKS[tid], re.M)
        key, value = HELPS.get(tid, ("", ""))
        fits = [p for p in catalog.problems.values() if p.get("asked") and bool(p.get("tables")) == (t["track"] == "sql") and (p.get(key) == value if key else look.search(p["solution"] or ""))]
        demo = dict(code=t["after"], function="", args=[ROWS], tables=SALES) if t["track"] == "sql" else dict(code=t["after"], function=t["function"], args=t["cases"][0])
        with store.connect() as db:
            return dict({k: v for k, v in t.items() if k not in ("needs", "cases")}, done=tid in known(db), demo=demo, problems=rows(db, fits[:12]))

    @app.post("/api/tools/{tid}/check")
    async def check(tid: str, body: Code):
        """The rewrite must give the same results, and use the tool."""
        t = find(tid)
        for args in [ROWS, FEW] if t["track"] == "sql" else t["cases"]:
            right, _, _ = await run_in_threadpool(result, t, t["after"], args)
            mine, failed, _ = await run_in_threadpool(result, t, body.code, args)
            if failed or (sorted(map(repr, mine)) != sorted(map(repr, right)) if t["track"] == "sql" else mine != right):
                shown = "these rows" if t["track"] == "sql" else f"{t['function']}({', '.join(map(repr, args))})"
                return dict(ok=False, text=f"It stops with an error: {failed['error']}" if failed else f"For {shown} it gives {mine!r:.300}, not {right!r:.300}.")
        if t["track"] == "sql":
            text = re.sub(r"--[^\n]*|'[^']*'", " ", body.code).upper()
            missing = [w for w in t["needs"] if not re.search(rf"\b{w}\b", text)]
        else:
            missing = lacking(t, body.code)
        if missing:
            return dict(ok=False, text="The results are right, but the new tool is not in it yet. That is what this exercise is about.")
        with store.connect() as db:
            db.execute("INSERT INTO training(game,problem,won,day) VALUES('tool',?,1,?)", (tid, review.today()))
        return dict(ok=True, text="Same results, and written like a professional.")

    @app.post("/api/problems/{pid}/advice")
    def look_at(pid: str, body: Code):
        p = problem(pid)
        found = [] if p.get("tables") else advice(body.code)
        return [dict(id=x["tool"], title=every[x["tool"]]["title"], line=x["line"]) for x in found if x["tool"] in every][:3]
