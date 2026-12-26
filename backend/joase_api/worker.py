import ast
import builtins
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import traceback
import types

# -I excludes the script directory. Import only our adjacent replay module.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard
import nodes
import sql
from trace import capture, tally

# What coding sites import for you.
READY = '''from typing import *
from collections import *
from functools import *
from itertools import *
from heapq import *
from bisect import *
from math import inf, gcd, sqrt, ceil, floor
import collections, functools, itertools, heapq, bisect, math, random, re, string'''

FILENAME = "learner.py"


def details(exc):
    line = getattr(exc, "lineno", None)
    for frame in traceback.extract_tb(exc.__traceback__):
        if frame.filename == FILENAME:
            line = frame.lineno
    kind = "memory" if isinstance(exc, MemoryError) else "error"
    if isinstance(exc, EOFError):
        text = "input() does not work here. Your function already receives its values."
    else:
        text = exc.msg if isinstance(exc, SyntaxError) else str(exc)
    return kind, f"{type(exc).__name__}: {text}" if text else type(exc).__name__, line


def script(payload):
    """Runs a whole program as Python itself would. input() reads the lines from the box."""
    sys.stdin = io.StringIO("".join(line + "\n" for line in payload["lines"]))

    def ask(prompt=""):
        print(prompt, end="")
        line = sys.stdin.readline()
        if not line:
            raise EOFError
        print(line, end="")
        return line.rstrip("\n")
    vars(builtins)["input"] = ask
    try:
        tree = ast.parse(payload["code"], filename=FILENAME)
        code = compile(tree, FILENAME, "exec")
    except (SyntaxError, ValueError, RecursionError) as exc:
        _, error, line = details(exc)
        return dict(error=error, line=line, steps=[], result=None, truncated=False)
    # A real module, so that dataclasses and pickling find their own code.
    module = types.ModuleType("__main__")
    sys.modules["__main__"] = module
    if "trace" in payload:
        shown = capture(lambda: exec(code, vars(module)), [], tree, FILENAME)
        return dict(shown, result=None)
    try:
        exec(code, vars(module))
    except SystemExit:
        pass
    except BaseException as exc:
        _, error, line = details(exc)
        if isinstance(exc, EOFError):
            error = "Your program asked for more input. Write one line for each input() into the box."
        if isinstance(exc, ModuleNotFoundError):
            error += ". JOASE brings only the library that belongs to Python itself, so packages such as numpy do not work here."
        return dict(error=error, line=line)
    return dict(error=None, line=None)


def main(folder):
    payload = json.loads((folder / "request").read_text(encoding="utf8"))
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf8", write_through=True)

    careful = bool(payload.get("careful")) and sys.platform != "emscripten"
    # For code by the AI the process is locked before that code begins, so its one file is open from the start.
    only = open(folder / "result", "w", encoding="utf8") if careful else None

    def save(data, name="result"):
        text = json.dumps(data, allow_nan=False)
        if only is None:
            (folder / name).write_text(text, encoding="utf8")
        elif name == "result":
            only.seek(0)
            only.truncate()
            only.write(text)
            only.flush()

    code, name = payload["code"], payload["function"]

    def kinds(args):
        return payload.get("kinds") if isinstance(payload.get("kinds"), list) else [None] * len(args)

    if "script" in payload:
        return save(script(payload))
    tables = payload.get("tables")
    if tables and "trace" in payload:
        return save(sql.stages(tables, code, payload["args"][0], payload.get("after")))
    try:
        tree = ast.parse("" if tables else code, filename=FILENAME)
        if payload.get("careful") and (why := guard.refuse(tree)):
            raise PermissionError(f"Code by the AI may only compute. This one uses {why}.")
        scope = {"__name__":"__learner__"}
        exec(READY, scope)
        scope.update(ListNode=nodes.ListNode, TreeNode=nodes.TreeNode)
        ready = set(scope)
        ready_to_run = compile(tree, FILENAME, "exec")
        if careful:
            guard.lock()
        exec(ready_to_run, scope)
        # Pasted code often brings its own node classes. Then the inputs must be made of those.
        for key in ("ListNode", "TreeNode"):
            if isinstance(scope[key], type):
                setattr(nodes, key, scope[key])
        owner = scope.get("Solution")
        if tables:
            fn, found = sql.query(tables, code, payload.get("after")), True
        elif payload.get("kinds") == "design":
            owner = scope.get(name)
            found = isinstance(owner, type) and name not in ready

            def fn(calls, values):
                """Makes the object with the first values, then makes one call after the other."""
                thing = owner(*values[0])
                return [None] + [getattr(thing, call)(*given) for call, given in zip(calls[1:], values[1:])]
        elif isinstance(owner, type):
            def fn(*args):
                return getattr(owner(), name)(*args)
            found = callable(getattr(owner, name, None))
        else:
            fn = scope.get(name)
            found = callable(fn) and name not in ready
        if not found:
            line = next((n.lineno for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))),1)
            exc = NameError(f"Define a {'class' if payload.get('kinds') == 'design' else 'function'} named {name}.")
            exc.lineno = line
            raise exc
    except BaseException as exc:
        problem = details(exc)
    else:
        problem = None
    if "count" in payload:
        steps = []
        for args in [] if problem else payload["inputs"]:
            steps.append(tally(fn, [nodes.build(v, k) for v, k in zip(args, kinds(args))], FILENAME))
            save(dict(steps=steps))  # what is known so far, if the time runs out
        return save(dict(steps=steps))
    if "trace" in payload:
        if problem:
            save(dict(steps=[],result=None,truncated=False,error=f"Line {problem[2]}: {problem[1]}"))
        else:
            save(capture(fn, [nodes.build(v, k) for v, k in zip(payload["args"], kinds(payload["args"]))], tree, FILENAME))
        return
    count = 0
    small_only = True
    first = None
    every = hashlib.sha256()
    for i, case in enumerate(payload["tests"]):
        save(dict(case=i,tests_passed=count,failure=first), f"case-{i:08d}")
        actual = None
        failure = problem
        if not problem:
            try:
                args = [nodes.build(v, k) for v, k in zip(copy.deepcopy(case["args"]), kinds(case["args"]))]
                actual = fn(*args)
                expected = case["expected"]
                if payload["compare"] == "mutated_first_arg":
                    actual = args[0]
                actual = nodes.flat(actual)
                if payload.get("nodes_out") and actual is None:
                    actual = []  # sites write an empty list or tree as []
                if tables:
                    matches = sql.same(actual, expected, payload["compare"] == "rows_in_order")
                elif payload["compare"] == "return_unordered":
                    matches = isinstance(actual, (tuple,list)) and sorted(map(repr,actual)) == sorted(map(repr,expected))
                else:
                    matches = actual == expected
                if not matches:
                    failure = ("wrong_answer","The result differs from the expected value.",None)
            except BaseException as exc:
                failure = details(exc)
        if failure:
            small_only &= all(len(rows)<=1 for rows in case["args"][0].values()) if tables else any(isinstance(v,(list,str,dict)) and len(v)<=1 for v in case["args"])
        if failure:
            every.update(f"{i}:{failure[0]}:{actual!r}"[:2000].encode("utf8", "replace"))
        if failure and first is None:
            try:
                actual = json.loads(json.dumps(actual, allow_nan=False))
            except (ValueError, TypeError, RecursionError):
                actual = type(actual).__name__
            first = dict(kind=failure[0], input=case["args"], expected=case["expected"],
                         actual=actual,error=failure[1],line=failure[2])
            if tables:
                first["columns"] = getattr(fn, "columns", []) if not problem else []
        count += int(failure is None)
    save(dict(finished=True,digest=every.hexdigest()[:16],tests_passed=count,failure=first,small_only=small_only))


if __name__ == "__main__":
    main(Path(sys.argv[1]))

