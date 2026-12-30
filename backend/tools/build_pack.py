"""Turns the short problem descriptions in tools/packs into content folders.
Every answer is worked out twice, by two different solutions, before it becomes a test.
Run in backend: python tools/build_pack.py [pack name ...] [--replace]"""
import json
import pathlib
import random
import re
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE / "packs")]
from joase_api import sql
from joase_api.content import save
from joase_api.memory import TITLES
from joase_api.runner import execute

LOCK = threading.Lock()  # packs share one random generator
ROOT = HERE.parents[1] / "content"
SITES = dict(leetcode=("Similar on LeetCode", "https://leetcode.com/problems/{}/"), hackerrank=("Similar on HackerRank", "https://www.hackerrank.com/challenges/{}/problem"),
             datalemur=("Similar on DataLemur", "https://datalemur.com/questions/{}"), stratascratch=("Similar on StrataScratch", "https://platform.stratascratch.com/coding/{}"),
             cses=("From CSES, adapted (CC BY-NC-SA 4.0)", "https://cses.fi/problemset/task/{}"), pgexercises=("From PostgreSQL Exercises, adapted (CC BY-SA 3.0)", "https://pgexercises.com/questions/{}.html"))


def answers(code, p, tests):
    """What the code returns for each test, or None and why. Big inputs run alone, because they may be too slow."""
    def group(some):
        request = dict(code=code, inputs=[t["args"] for t in some], **{k: p.get(k) for k in ("function", "compare", "kinds", "nodes_out", "tables", "after")})
        late = None
        try:
            done = subprocess.run([sys.executable, "-I", str(HERE / "learn.py")], input=json.dumps(request).encode(), capture_output=True, timeout=6 if len(some) == 1 else 40)
            out, error = done.stdout, done.stderr.decode("utf8", "replace")[-600:]
        except subprocess.TimeoutExpired as exc:
            out, error, late = exc.stdout or b"", "too slow", True
        lines = [json.loads(line) for line in out.splitlines() if line.strip()]
        return [(v, None) for v in lines] + [(None, dict(kind="timeout" if late else "error", error=error))] * (len(some) - len(lines))
    big = [len(json.dumps(t["args"])) > 1500 for t in tests]
    groups = [[t for t, b in zip(tests, big) if not b], *[[t] for t, b in zip(tests, big) if b]]
    with ThreadPoolExecutor(4) as pool:
        small, *rest = pool.map(group, groups)
    small, rest = iter(small), iter(r[0] for r in rest)
    return [next(rest) if b else next(small) for b in big]


def agree(a, b, compare):
    if compare.startswith("rows"):
        return sql.same(a, b, compare == "rows_in_order")
    return sorted(map(repr, a)) == sorted(map(repr, b)) if compare == "return_unordered" else a == b


def build(raw, place):
    p = {k: v.strip("\n") if isinstance(v, str) else v for k, v in raw.items()}
    is_sql = "tables" in p
    kind = "sql" if is_sql else "py"
    if is_sql:
        p.update(function="query", compare=p.get("compare", "rows"))
    else:
        p.update(function=re.match(r"def (\w+)\(", p["solution"])[1], compare=p.get("compare", "return"))
    assert len(p["hints"]) == 3, "three hints are needed"
    assert p["level"] in ("easy", "medium", "hard"), "unknown level"
    with LOCK:
        random.seed(p["id"])
        inputs = [*p["shown"], *p["more"]()]
    tests, seen = [], set()
    for args in inputs:
        args = [args] if is_sql else args
        key = json.dumps(args)
        if key not in seen:
            seen.add(key)
            tests.append(dict(args=json.loads(key), expected=None, visible=len(tests) < len(p["shown"])))
    assert len(tests) >= (4 if is_sql else 10), f"only {len(tests)} different tests"
    first = answers(p["solution"], p, tests)
    second = answers(p["second"], p, tests)
    checked = 0
    for t, (mine, broke), (other, late) in zip(tests, first, second):
        assert broke is None, f"solution: {str(broke)[:300]}"
        t["expected"] = mine
        if late and (late["kind"] == "timeout" or "MemoryError" in late["error"]) and len(json.dumps(t["args"])) > 1500:
            continue  # the second solution may be a slow one
        assert late is None, f"second: {str(late)[:300]}"
        assert agree(mine, other, p["compare"]), f"the two solutions disagree on {str(t['args'])[:300]}: {str(mine)[:200]} and {str(other)[:200]}"
        checked += 1
    assert checked >= min(8, len(tests) - 1), f"only {checked} tests were checked twice"
    assert len({json.dumps(t["expected"]) for t in tests}) > 1, "every test has the same answer"
    if is_sql:
        assert any(t["expected"] for t in tests), "every answer is empty"
        # Ties would make a correct query fail when the order counts.
    wrong = {}
    for i, (code, label) in enumerate(p["wrong"], 1):
        assert label in TITLES, f"unknown mistake type {label}"
        if isinstance(code, tuple):
            assert code[0] in p["solution"], f"wrong answer pattern missing: {code[0]}"
            code = p["solution"].replace(*code)
        assert not execute(code, p["function"], tests, p["compare"], p.get("kinds"), p.get("nodes_out", False), p.get("tables"), p.get("after"))["passed"], f"wrong answer {i} passes every test"
        wrong[f"wrong_{i}.{kind}"] = label, code
    shown = [t for t in tests if t["visible"]]
    whys = [*p.get("whys", []), *[""] * len(shown)]
    examples = [dict(input=t["args"], output=t["expected"], why=w) for t, w in zip(shown, whys)]
    tests.sort(key=lambda t: len(json.dumps(t["args"])))
    link = None
    for site, (title, url) in SITES.items():
        if p.get(site):
            link = dict(title=title, url=url.format(p[site]))
    out = dict(id=p["id"], title=p["title"], topic=p["topic"], method=p["method"], order=p.get("order", place), difficulty=p["level"], statement=p["statement"], examples=examples,
               constraints=p.get("limits", []), function=p["function"], compare=p["compare"], tests=tests, time=p.get("time"), space=p.get("space"),
               mistakes=sorted({label for label, _ in wrong.values()} | {"misread"} | set(p.get("mistakes", []))), hints=p["hints"], wrong={n: label for n, (label, _) in wrong.items()}, link=link)
    for key in ("kinds", "nodes_out", "tables", "after", "columns", "also"):
        if p.get(key):
            out[key] = p[key]
    folder = ROOT / "problems" / p["id"]
    folder.mkdir(exist_ok=True)
    for old in folder.iterdir():
        old.unlink()
    def put(name, text):
        (folder / name).write_text(text, encoding="utf8", newline="\n")
    put(f"solution.{kind}", p["solution"] + "\n")
    put(f"starter.{kind}", "-- Write your query here\n" if is_sql else re.search(r"(?m)^def .*:$", p["solution"])[0] + "\n    pass\n")
    for name, (_, code) in wrong.items():
        put(name, code.strip("\n") + "\n")
    save(folder / "problem.json", out)


def main(names, replace):
    bad = made = 0
    for name in names or sorted(f.stem for f in (HERE / "packs").glob("*.py")):
        rows = __import__(name).P
        todo = [(raw, place) for place, raw in enumerate(rows, 100) if replace or not (ROOT / "problems" / raw["id"] / "problem.json").exists()]

        def attempt(job):
            try:
                build(*job)
            except Exception as exc:
                return f"{name}/{job[0]['id']}: {type(exc).__name__} {str(exc)[:700]}"
        with ThreadPoolExecutor(3) as pool:
            for problem in pool.map(attempt, todo):
                made += problem is None
                bad += problem is not None
                if problem:
                    print(problem, flush=True)
    print(f"{made} built, {bad} failed")
    return bad


if __name__ == "__main__":
    raise SystemExit(bool(main([a for a in sys.argv[1:] if a != "--replace"], "--replace" in sys.argv)))
