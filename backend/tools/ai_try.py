"""Lets the local AI model solve every problem from its text alone, and runs the real tests on its answers.
A pass shows that text and tests agree. A fail means little: the model is small. Run in backend with Ollama on:
python tools/ai_try.py results.json [--model=name] [problem id ...]"""
import json
import pathlib
import re
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from joase_api import ai
from joase_api.content import Catalog
from joase_api.db import MODELS
from joase_api.runner import execute

ROOT = pathlib.Path(__file__).resolve().parents[2] / "content"


def ask(prompt, heat, model):
    # Models that can think first would use up all their room on a 4 GB card and never answer.
    body = dict(model=model, stream=False, think=False, keep_alive=ai.KEEP, messages=[dict(role="user", content=prompt)],
                options=dict(temperature=heat, num_predict=900, num_ctx=4096, seed=7))
    request = urllib.request.Request(ai.BASE + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    for wait in (5, 20, 60, None):
        try:
            text = json.loads(urllib.request.urlopen(request, timeout=600).read())["message"]["content"]
            break
        except OSError:  # Ollama sometimes needs a moment, for example when it reloads the model
            if wait is None:
                raise
            time.sleep(wait)
    found = re.search(r"```(?:\w+)?\n(.*?)(?:```|\Z)", text, re.S)
    return found[1] if found else text


def prompt_for(p):
    if p.get("tables"):
        tables = "\n".join(f"Table {t['name']}({', '.join(' '.join(c) for c in t['columns'])}). {t.get('note', '')}" for t in p["tables"])
        shown = "\n".join(f"Data: {json.dumps(x['input'][0])}\nAnswer rows: {json.dumps(x['output'])}" for x in p["examples"])
        return f"Write one SQLite query.\n\n{p['statement']}\n\n{tables}\nAnswer columns: {', '.join(p.get('columns') or [])}\n\n{shown}\n\nReply with only the SQL in a code block."
    shown = "\n".join(f"Input: {', '.join(f'{n} = {json.dumps(v)}' for n, v in zip(p['params'], x['input']))}\nOutput: {json.dumps(x['output'])}" for x in p["examples"])
    place = "Change the first input in place and return nothing.\n" if p["compare"] == "mutated_first_arg" else ""
    return f"Complete this Python code. It must be fast enough for large inputs.\n\n{p['statement']}\n{place}\n{shown}\n\n{p['starter']}\n\nReply with only the finished class in a code block."


def main(out, only, model):
    out = pathlib.Path(out)
    done = json.loads(out.read_text(encoding="utf8")) if out.exists() else {}
    for p in Catalog(ROOT).problems.values():
        if (only and p["id"] not in only) or (not only and p["id"] in done):
            continue
        start = time.time()
        for heat in (0, .5) if model == MODELS["chat_model"] else (.6,):
            code = ask(prompt_for(p), heat, model)
            r = execute(code, p["function"], p["tests"], p["compare"], p.get("kinds"), p.get("nodes_out", False), p.get("tables"), p.get("after"))
            if r["passed"]:
                break
        f = r["failure"]
        done[p["id"]] = dict(passed=r["passed"], score=f"{r['tests_passed']}/{r['tests_total']}", kind=f and f["kind"], error=f and str(f["error"])[:200], code=code, seconds=round(time.time() - start, 1))
        out.write_text(json.dumps(done, indent=1), encoding="utf8")
    print(sum(d["passed"] for d in done.values()), "of", len(done), "solved")


if __name__ == "__main__":
    given = [a for a in sys.argv[1:] if not a.startswith("--model=")]
    main(given[0], given[1:], next((a[8:] for a in sys.argv if a.startswith("--model=")), MODELS["chat_model"]))
