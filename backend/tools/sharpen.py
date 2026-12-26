"""Adds tests for small mistakes that slip through (see mutate.py). New inputs come from each pack's own generator, so they
keep the rules of the problem, and both solutions must agree on the answer. Run: python tools/sharpen.py report.json"""
import json
import pathlib
import random
import sys
from concurrent.futures import ThreadPoolExecutor

import build_pack
from build_pack import HERE, LOCK, ROOT, agree, answers
from joase_api.content import save

TRIES = 60


def sharpen(raw, alive):
    folder = ROOT / "problems" / raw["id"]
    p = json.loads((folder / "problem.json").read_text(encoding="utf8"))
    is_sql = bool(p.get("tables"))
    known, fresh = {json.dumps(t["args"]) for t in p["tests"]}, []
    with LOCK:
        for seed in range(TRIES):
            random.seed(f"{raw['id']} {seed}")
            for args in raw["more"]():
                args = json.loads(json.dumps([args] if is_sql else args))
                key = json.dumps(args)
                if key not in known and len(key) < (3000 if is_sql else 700):
                    known.add(key)
                    fresh.append(dict(args=args))
    fresh = sorted(fresh, key=lambda t: len(json.dumps(t["args"])))[:900]
    if not fresh:
        return raw["id"], 0, len(alive)
    right = answers(raw["solution"], p, fresh)
    added, left = [], 0
    for m in alive:
        if any(m["id"] in t["kills"] for t in added):
            continue
        theirs = answers(m["code"], p, fresh)
        hit = next((i for i, (a, b) in enumerate(zip(right, theirs)) if a[1] is None and (b[1] is not None or not agree(b[0], a[0], p["compare"]))), None)
        if hit is None:
            left += 1
            continue
        second = answers(raw["second"], p, [fresh[hit]])[0]
        assert second[1] is None and agree(right[hit][0], second[0], p["compare"]), f"{raw['id']}: the solutions disagree on {fresh[hit]}"
        added.append(dict(args=fresh[hit]["args"], expected=right[hit][0], visible=False, kills={m["id"]}))
    if added:
        p["tests"] = sorted(p["tests"] + [{k: v for k, v in t.items() if k != "kills"} for t in added], key=lambda t: len(json.dumps(t["args"])))
        save(folder / "problem.json", p)
    return raw["id"], len(added), left


if __name__ == "__main__":
    report = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf8"))
    jobs = []
    for name in sorted(f.stem for f in (HERE / "packs").glob("*.py")):
        for raw in __import__(name).P:
            alive = report.get(raw["id"], {}).get("alive")
            if alive:
                raw = {k: v.strip("\n") if isinstance(v, str) else v for k, v in raw.items()}
                jobs.append((raw, [dict(a, id=i) for i, a in enumerate(alive)]))
    with ThreadPoolExecutor(6) as pool:
        for pid, added, left in pool.map(lambda job: sharpen(*job), jobs):
            print(f"{pid}: {added} tests added, {left} mistakes make no difference on {TRIES} rounds of inputs", flush=True)
