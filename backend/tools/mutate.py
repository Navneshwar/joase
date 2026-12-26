"""Checks how sharp the tests are. Makes one small mistake at a time in each model solution and runs the tests.
A mistake that passes every test is either harmless or shows a missing test. Run in backend:
python tools/mutate.py report.json [problem id ...]"""
import ast
from concurrent.futures import ThreadPoolExecutor
import copy
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from joase_api.content import Catalog
from joase_api.runner import execute

ROOT = pathlib.Path(__file__).resolve().parents[2] / "content"
SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Add: ast.Sub, ast.And: ast.Or, ast.Or: ast.And}
SQL = [(r"(?i)\bLEFT JOIN\b", "JOIN"), (r"(?i)(?<!LEFT )(?<!CROSS )\bJOIN\b", "LEFT JOIN"), (r"<(?![=>])", "<="), (r"(?<!<)>(?!=)", ">="), (r"<=", "<"), (r">=", ">"),
       (r"(?i)\bDISTINCT ", ""), (r"(?i) DESC\b", ""), (r"(?i)\bDENSE_RANK\b", "RANK"), (r"(?i)\bROW_NUMBER\b", "RANK"), (r"(?i)(?<!_)\bRANK\b", "ROW_NUMBER"), (r"(?i)\bUNION ALL\b", "UNION"),
       (r"(?i)\bAND\b(?! [\d'c])", "OR"), (r"(?i)COALESCE\(((?:[^,()]|\([^()]*\))+), [^()]+\)", r"\1"), (r"(?i)\bMIN\(", "MAX("), (r"(?i)\bMAX\(", "MIN("), (r"\* 1(?:00)?\.0", "* 1")]


def python_mutants(code):
    tree = ast.parse(code)
    spots = [(i, n) for i, n in enumerate(ast.walk(tree))]
    for i, n in spots:
        changes = []
        if isinstance(n, ast.Compare) and type(n.ops[0]) in SWAP:
            changes.append(lambda m: m.ops.__setitem__(0, SWAP[type(m.ops[0])]()))
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)) and isinstance(n.right, ast.Constant) and n.right.value == 1:
            changes.append(lambda m: setattr(m.right, "value", 0))
        if isinstance(n, ast.BoolOp):
            changes.append(lambda m: setattr(m, "op", SWAP[type(m.op)]()))
        if isinstance(n, ast.Constant) and type(n.value) is int and n.value in (0, 1):
            changes.append(lambda m: setattr(m, "value", 1 - m.value))
        if isinstance(n, ast.Name) and n.id in ("min", "max"):
            changes.append(lambda m: setattr(m, "id", "max" if m.id == "min" else "min"))
        if isinstance(n, ast.Continue) or isinstance(n, ast.Break):
            changes.append("pass")
        for change in changes:
            other = copy.deepcopy(tree)
            node = next(x for k, x in enumerate(ast.walk(other)) if k == i)
            if change == "pass":
                for parent in ast.walk(other):
                    for field in ("body", "orelse"):
                        rows = getattr(parent, field, None)
                        if isinstance(rows, list) and node in rows:
                            rows[rows.index(node)] = ast.Pass()
            else:
                change(node)
            yield n.lineno if hasattr(n, "lineno") else 0, ast.unparse(other)


def sql_mutants(code):
    for pattern, new in SQL:
        for m in re.finditer(pattern, code):
            yield code[:m.start()].count("\n") + 1, code[:m.start()] + m.expand(new) + code[m.end():]


def check(p):
    kind = "sql" if p.get("tables") else "py"
    code = (ROOT / "problems" / p["id"] / f"solution.{kind}").read_text(encoding="utf8")
    plain = ast.unparse(ast.parse(code)) if kind == "py" else code
    alive, total, seen = [], 0, {plain}
    # Slow tests cost time and say little about small mistakes, so they come last.
    tests = sorted(p["tests"], key=lambda t: len(json.dumps(t["args"])))
    small = [t for t in tests if len(json.dumps(t["args"])) < 4000]
    for line, mutant in python_mutants(code) if kind == "py" else sql_mutants(code):
        if mutant in seen:
            continue
        seen.add(mutant)
        total += 1
        rest = p["compare"], p.get("kinds"), p.get("nodes_out", False), p.get("tables"), p.get("after")
        if execute(mutant, p["function"], small, *rest)["passed"] and execute(mutant, p["function"], tests, *rest)["passed"]:
            alive.append(dict(line=line, code=mutant))
    return p["id"], dict(total=total, alive=alive)


if __name__ == "__main__":
    out, only = pathlib.Path(sys.argv[1]), sys.argv[2:]
    found = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    problems = [p for p in Catalog(ROOT).problems.values() if (p["id"] in only if only else p["id"] not in found)]
    with ThreadPoolExecutor(8) as pool:
        for pid, result in pool.map(check, problems):
            found[pid] = result
            out.write_text(json.dumps(found, indent=1), encoding="utf8")
    print(sum(r["total"] for r in found.values()), "small mistakes,", sum(len(r["alive"]) for r in found.values()), "not noticed, in", sum(bool(r["alive"]) for r in found.values()), "problems")
