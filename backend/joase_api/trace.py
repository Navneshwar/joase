import ast
from collections import defaultdict
import reprlib
import sys

import nodes


def short(value):
    if type(value) in (str, int, float, bool, list, dict, tuple, type(None)):
        return reprlib.repr(value)[:120]
    return f"<{type(value).__name__}>"


def value(obj, stack=False, indexed=False):
    if isinstance(obj, nodes.ListNode):
        return dict(t="list", v=[short(v) for v in nodes.flat(obj)[:64]])
    if isinstance(obj, nodes.TreeNode):
        return dict(t="other", v=short(nodes.flat(obj)))
    if type(obj) is list or (indexed and type(obj) is str):
        return dict(t="stack" if stack else "list", v=[v if type(obj) is str else short(v) for v in obj[:64]])
    scalar = type(obj) in (str, int, float, bool, type(None))
    return dict(t="scalar" if scalar else "other", v=short(obj))


def facts(tree):
    """Which names index which sequences on each line, and which lists are used as a stack."""
    indexes = defaultdict(list)
    walked = set()
    calls = defaultdict(set)
    ordinary = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
            name, method = n.func.value.id, n.func.attr
            calls[name].add(method)
            if method == "pop" and n.args:
                ordinary.add(name)
        if isinstance(n, (ast.For, ast.comprehension)):
            source = n.iter.args[0] if isinstance(n.iter, ast.Call) and getattr(n.iter.func, "id", "") == "enumerate" and n.iter.args else n.iter
            if isinstance(source, ast.Name):
                walked.add(source.id)
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name):
            if ast.unparse(n.slice) == "-1":
                calls[n.value.id].add("pop")  # reading the top counts like taking it
            else:
                ordinary.add(n.value.id)
            if isinstance(n.slice, ast.Name) and isinstance(n.ctx, ast.Load):
                indexes[n.lineno].append((n.slice.id, n.value.id))
    return indexes, walked, {name for name, used in calls.items() if {"append", "pop"} <= used} - ordinary


class StepLimit(BaseException):
    pass


def capture(fn, args, tree, filename):
    indexes, walked, stacks = facts(tree)
    indexed = {seq for links in indexes.values() for _, seq in links} | walked
    steps = []
    seen = {}
    scopes = []
    observed = defaultdict(set)
    result = error = None
    truncated = False

    def hook(frame, event, arg):
        if frame.f_code.co_filename != filename:
            return None
        if event == "return":
            seen.pop(frame, None)
        if event != "line":
            return hook
        if len(steps) >= 2000:
            raise StepLimit()
        variables = frame.f_locals
        links = seen.setdefault(frame, defaultdict(set))
        for idx, seq in indexes[frame.f_lineno]:
            if type(variables.get(seq)) in (list, str) and type(variables.get(idx)) is int:
                links[idx].add(seq)
                observed[frame.f_code, idx].add(seq)
        pointers = []
        for idx, names in links.items():
            if len(names) == 1 and type(variables.get(idx)) is int:
                seq = next(iter(names))
                if type(variables.get(seq)) in (list, str):
                    pointers.append(dict(name=idx, list=seq, index=variables[idx]))
        scopes.append(frame.f_code)
        steps.append(dict(line=frame.f_lineno, pointers=pointers,
                          vars={k:value(v, k in stacks, k in indexed) for k,v in list(variables.items())[:32]
                                if not k.startswith("__") and k != "self"}))
        return hook

    sys.settrace(hook)
    try:
        result = value(fn(*args))
    except StepLimit:
        truncated = True
    except BaseException as exc:
        error = str(exc) or type(exc).__name__
    finally:
        sys.settrace(None)
    for scope, step in zip(scopes, steps):
        step["pointers"] = [p for p in step["pointers"] if len(observed[scope, p["name"]]) == 1]
    return dict(steps=steps,result=result,error=error,truncated=truncated)

