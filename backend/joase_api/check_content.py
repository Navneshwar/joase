import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from .content import Catalog, save
from .memory import sign
from .runner import execute


def same(a, b):
    """Two signs of one wrong answer. A run that a limit cut off has no digest and may miss its last tests, depending on how busy
    the PC is, so then only the first failure counts. An endless loop that fills a list can end by memory or by time."""
    if not a or not b or (a[4] and b[4]):
        return a == b
    kind = lambda s: "limit" if s[1] in ("memory","timeout") else s[1]
    return [kind(a),*a[2:4]] == [kind(b),*b[2:4]]


def right(code, *rest):
    """Runs an answer that must pass. A busy PC can stop it by the time limit, so only that gets a second try."""
    result = execute(code, *rest)
    return execute(code, *rest) if not result["passed"] and sign(result)[1] == "timeout" else result


def check_one(root, topics, p, write):
    errors = []
    pid = p["id"]
    folder = root/"problems"/pid
    if p["topic"] not in topics:
        errors.append(f"{pid}: unknown topic")
    wrong = set(p["wrong"])
    if not wrong or wrong != {f.name for f in folder.glob("wrong_*.*")}:
        errors.append(f"{pid}: wrong solution files do not match the manifest")
    nodes = p.get("kinds"), p.get("nodes_out",False), p.get("tables"), p.get("after")
    signs = {}
    answer = "solution.sql" if p.get("tables") else "solution.py"
    for filename in [answer,*sorted(wrong)]:
        code = (folder/filename).read_text(encoding="utf-8-sig")
        r = (right if filename == answer else execute)(code,p["function"],p["tests"],p["compare"],*nodes)
        if filename != answer:
            visible = [t for t in p["tests"] if t["visible"]]
            signs[filename] = dict(run=sign(execute(code,p["function"],visible,p["compare"],*nodes)),submit=sign(r))
        if r["passed"] != (filename==answer):
            errors.append(f"{pid}/{filename}: unexpected test result {str(r['failure'])[:300]}")
    # Learners see the class form, so it must pass as well.
    r = right(p["solution"],p["function"],p["tests"],p["compare"],*nodes)
    if not r["passed"]:
        errors.append(f"{pid}: the class form of the solution fails {str(r['failure'])[:300]}")
    if write:
        path = folder/"problem.json"
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        save(path,data | dict(signs=signs))
    elif p.get("signs",{}).keys() != signs.keys() or not all(same(p["signs"][f][m],signs[f][m]) for f in signs for m in ("run","submit")):
        errors.append(f"{pid}: known failure signs are out of date, run with --write")
    return errors


def check(root, write=False):
    catalog = Catalog(root)
    if not catalog.problems:
        return ["No problems found."]
    with ThreadPoolExecutor(8) as pool:
        found = pool.map(lambda p: check_one(root,catalog.topics,p,write),catalog.problems.values())
        return [e for errors in found for e in errors]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--content",type=Path,default=Path(__file__).resolve().parents[2]/"content")
    parser.add_argument("--write",action="store_true",help="record how each wrong answer fails")
    args = parser.parse_args()
    errors = check(args.content,args.write)
    print("\n".join(errors) or "Every reference passed and every wrong solution failed.")
    raise SystemExit(bool(errors))

