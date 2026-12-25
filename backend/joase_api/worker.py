import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

# -I excludes the script directory. Import only our adjacent replay module.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nodes
from trace import capture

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


def main(folder):
    payload = json.loads((folder / "request").read_text(encoding="utf8"))
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf8", write_through=True)

    def save(data, name="result"):
        (folder / name).write_text(json.dumps(data, allow_nan=False), encoding="utf8")

    code, name = payload["code"], payload["function"]

    def kinds(args):
        return payload.get("kinds") or [None] * len(args)

    try:
        tree = ast.parse(code, filename=FILENAME)
        scope = {"__name__":"__learner__"}
        exec(READY, scope)
        scope.update(ListNode=nodes.ListNode, TreeNode=nodes.TreeNode)
        ready = set(scope)
        exec(compile(tree, FILENAME, "exec"), scope)
        owner = scope.get("Solution")
        if isinstance(owner, type):
            def fn(*args):
                return getattr(owner(), name)(*args)
            found = callable(getattr(owner, name, None))
        else:
            fn = scope.get(name)
            found = callable(fn) and name not in ready
        if not found:
            line = next((n.lineno for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))),1)
            exc = NameError(f"Define a function named {name}.")
            exc.lineno = line
            raise exc
    except BaseException as exc:
        problem = details(exc)
    else:
        problem = None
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
                if payload["compare"] == "return_unordered":
                    matches = isinstance(actual, (tuple,list)) and sorted(map(repr,actual)) == sorted(map(repr,expected))
                else:
                    matches = actual == expected
                if not matches:
                    failure = ("wrong_answer","The result differs from the expected value.",None)
            except BaseException as exc:
                failure = details(exc)
        if failure:
            small_only &= any(isinstance(v,(list,str,dict)) and len(v)<=1 for v in case["args"])
        if failure:
            every.update(f"{i}:{failure[0]}:{actual!r}"[:2000].encode("utf8", "replace"))
        if failure and first is None:
            try:
                actual = json.loads(json.dumps(actual, allow_nan=False))
            except (ValueError, TypeError, RecursionError):
                actual = type(actual).__name__
            first = dict(kind=failure[0], input=case["args"], expected=case["expected"],
                         actual=actual,error=failure[1],line=failure[2])
        count += int(failure is None)
    save(dict(finished=True,digest=every.hexdigest()[:16],tests_passed=count,failure=first,small_only=small_only))


if __name__ == "__main__":
    main(Path(sys.argv[1]))

