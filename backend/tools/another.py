"""Builds content/another.json: a second, really different solution for a question, with what it uses.
Run in backend: python tools/another.py candidates.json  (a list of [id, source, code, similarity, result])"""
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from joase_api import runner, sql
from joase_api.content import Catalog, styled

ROOT = pathlib.Path(__file__).resolve().parents[2] / "content"
WORDS = [("sorting", {"sorted", "sort"}), ("a heap", {"heappush", "heappop", "heapify", "nlargest", "nsmallest", "heapreplace", "heappushpop"}), ("counting with Counter", {"Counter"}), ("groups with defaultdict", {"defaultdict"}),
         ("a queue", {"deque"}), ("binary search", {"bisect_left", "bisect_right", "bisect", "insort"}), ("remembered answers", {"cache", "lru_cache"}), ("trying every choice", {"combinations", "permutations", "product"}),
         ("running totals", {"accumulate"}), ("runs with groupby", {"groupby"})]
SQL = [("a window function", r"\bOVER\b"), ("a CTE", r"^\s*WITH\b"), ("NOT EXISTS", r"\bNOT\s+EXISTS\b"), ("EXISTS", r"(?<!NOT )(?<!NOT\n)\bEXISTS\b"), ("a join", r"\bJOIN\b"), ("grouping", r"\bGROUP\s+BY\b"), ("a subquery", r"\(\s*SELECT\b"), ("CASE", r"\bCASE\b"), ("UNION", r"\bUNION\b"), ("EXCEPT", r"\bEXCEPT\b"), ("DISTINCT", r"\bDISTINCT\b")]


def uses(code, name=None):
    if name is None:
        text = re.sub(r"--[^\n]*|'[^']*'", " ", code)
        return [w for w, look in SQL if re.search(look, text, re.I)]
    tree = ast.parse(code)
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    found = [w for w, look in WORDS if names & look]
    for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
        if any(isinstance(c, ast.Call) and (getattr(c.func, "id", "") == fn.name or getattr(c.func, "attr", "") == fn.name) for c in ast.walk(fn)):
            found.append("recursion")
            break
    if any(isinstance(n, (ast.Set, ast.SetComp)) for n in ast.walk(tree)) or "set" in names:
        found.append("a set")
    if any(isinstance(n, (ast.Dict, ast.DictComp)) for n in ast.walk(tree)):
        found.append("a dictionary")

    def deep(n, d=0):
        d += isinstance(n, (ast.For, ast.While, ast.comprehension))
        return max([d, *(deep(c, d) for c in ast.iter_child_nodes(n))])
    loops = deep(tree)
    if loops >= 2 and "recursion" not in found:
        found.append(f"{('two', 'three', 'four', 'five')[min(loops, 5) - 2]} loops inside each other")
    return found


def pretty(query):
    """One clause per line."""
    if "\n" in query.strip():
        return query.strip()
    spots = [start for word, start, _ in sql.clauses(query) if start and word != "WITH"]
    for at in reversed(spots):
        query = query[:at].rstrip() + "\n" + query[at:]
    return query.strip()


def roomy(code):
    """One statement per line, for code that was written to be short."""
    tree = ast.parse(code)
    lines = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.stmt)]
    return ast.unparse(tree) if len(lines) != len(set(lines)) else code


def main():
    problems = Catalog(ROOT).problems
    by = {}
    for pid, source, code, near, result in json.load(open(sys.argv[1], encoding="utf8")):
        if result and result[0] in ("ok", "timeout") and near <= .8 and problems[pid].get("asked"):
            by.setdefault(pid, []).append((result[0] == "timeout", source == "second", near, code))
    out, jobs = {}, []
    for pid, options in by.items():
        p, plain = problems[pid], problems[pid].get("tables")
        mine, chosen = uses(p["solution"], None if plain else p["function"]), []
        for slow, _, _, code in sorted(options):
            code = pretty(code) if plain else roomy(code)
            what = uses(code, None if plain else p["function"])
            # The same tools in another order teach nothing new.
            if set(what) == set(mine) or any(set(what) == set(c["uses"]) for c in chosen) or len(code.splitlines()) > 45 or len(chosen) == 2:
                continue
            chosen.append(dict(code=code.strip() + "\n", uses=what, slow=slow))
        if chosen:
            out[pid] = dict(model=mine, ways=chosen)
            jobs += [(p, c) for c in chosen]

    def check(job):
        p, c = job
        code = c["code"] if p.get("tables") else styled(p, c["code"])[0]
        r = runner.execute(code, p["function"], p["tests"], p["compare"], p.get("kinds"), p.get("nodes_out", False), p.get("tables"), p.get("after"))
        return p["id"], r["passed"] or (c["slow"] and r["failure"]["kind"] == "timeout"), r["failure"]
    with ThreadPoolExecutor(6) as pool:
        for pid, good, failure in pool.map(check, jobs):
            if not good:
                print("dropped", pid, str(failure)[:200])
                out.pop(pid, None)
    (ROOT / "another.json").write_text(json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf8", newline="\n")
    print(len(out), "questions,", sum(len(v["ways"]) for v in out.values()), "ways,", sum(w["slow"] for v in out.values() for w in v["ways"]), "slow")


if __name__ == "__main__":
    main()
