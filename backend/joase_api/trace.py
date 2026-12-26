import ast
from collections import defaultdict, deque
import inspect
import reprlib
import sys

import nodes


def short(value):
    if type(value) in (str, int, float, bool, list, dict, tuple, type(None)):
        try:
            return reprlib.repr(value)[:120]
        except ValueError:  # Python refuses to write out numbers with thousands of digits
            return "<huge number>"
    return f"<{type(value).__name__}>"


def link(v):
    """list or tree for a linked node, also for a class of the learner's own such as Node(data, next)."""
    if isinstance(v, nodes.ListNode):
        return "list"
    if isinstance(v, nodes.TreeNode):
        return "tree"
    fields = getattr(v, "__dict__", None)
    if type(fields) is dict and not isinstance(v, type):
        return "tree" if "left" in fields and "right" in fields else "list" if "next" in fields else None
    return None


def label(v):
    """What stands in the circle of a node."""
    fields = getattr(v, "__dict__", {})
    return short(next((fields[k] for k in ("val", "data", "value", "key", "info", "item") if k in fields), "?"))


def cell(v):
    return type(v) in (str, int, float, bool, type(None))


def picture(obj):
    """What a drawing needs beyond the plain text: a grid, pairs of key and value, or a loose collection."""
    if type(obj) is list and 0 < len(obj) <= 14 and all(type(row) is list and len(row) <= 16 and all(map(cell, row)) for row in obj) and any(obj):
        return dict(grid=[[short(v) for v in row] for row in obj])
    if isinstance(obj, dict) and len(obj) <= 24:
        return dict(pairs=[[short(k), short(v)] for k, v in obj.items()])
    if isinstance(obj, (set, frozenset, deque)) and len(obj) <= 24:
        return dict(bag=[short(v) for v in (obj if isinstance(obj, deque) else sorted(obj, key=repr))], ordered=isinstance(obj, deque))
    return {}


def value(obj, stack=False, indexed=False):
    return basic(obj, stack, indexed) | picture(obj)


class Shapes:
    """The linked nodes the code can reach, as numbered boxes with links. Equal drawings are stored once."""
    def __init__(self, args):
        self.args, self.ids, self.shapes = args, {}, []

    def number(self, node):
        # Keeping the node itself stops Python from giving its address to another one.
        return self.ids.setdefault(id(node), (len(self.ids), node))[0]

    def draw(self, frame):
        todo, seen, boxes, marks = deque(), set(), [], defaultdict(list)

        known = set()  # a list can hold itself

        def look(v):
            if link(v):
                todo.append(v)
            elif type(v) in (list, tuple, deque) and len(v) <= 40 and id(v) not in known:
                known.add(id(v))
                for x in v:
                    look(x) if type(x) in (tuple, list) or link(x) else None
        for v in self.args:
            look(v)
        for name, v in list(frame.f_locals.items()):
            look(v)
            if link(v):
                marks[self.number(v)].append(name)
        while todo and len(boxes) < 40:
            node = todo.popleft()
            if id(node) in seen:
                continue
            seen.add(id(node))
            links = [getattr(node, k, None) for k in (("next",) if link(node) == "list" else ("left", "right"))]
            links = [n if isinstance(n, type(node)) else None for n in links]
            boxes.append([self.number(node), label(node), *(None if n is None else self.number(n) for n in links)])
            todo.extend(n for n in links if n is not None)
        if not boxes:
            return None
        shape = dict(boxes=sorted(boxes), marks=dict(marks))
        if not self.shapes or self.shapes[-1] != shape:
            self.shapes.append(shape)
        return len(self.shapes) - 1


def calls(frame, filename):
    """The open calls from the first to the current one, like height(9)."""
    out = []
    while frame and len(out) < 30:
        code = frame.f_code
        if code.co_filename == filename and code.co_name.isidentifier():
            given = [frame.f_locals.get(n) for n in code.co_varnames[:code.co_argcount] if n != "self"][:3]
            text = ", ".join(label(v) if link(v) else short(v)[:24] for v in given)
            out.append(f"{code.co_name}({text})")
        frame = frame.f_back
    return out[::-1]


def basic(obj, stack=False, indexed=False):
    if isinstance(obj, nodes.ListNode):
        return dict(t="list", v=[short(v) for v in nodes.flat(obj)[:64]])
    if isinstance(obj, nodes.TreeNode):
        return dict(t="other", v=short(nodes.flat(obj)))
    if type(obj) is list or (indexed and type(obj) is str):
        return dict(t="stack" if stack else "list", v=[v if type(obj) is str else short(v) for v in obj[:100]], **(dict(size=len(obj)) if len(obj) > 100 else {}))
    if link(obj):
        return dict(t="other", v=f"{type(obj).__name__}({label(obj)})")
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
    shapes = Shapes(args)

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
        me = variables.get("self")
        whole = frame.f_code.co_name == "<module>"  # there, functions and imports are no interesting values
        # In a class of the learner's own, the interesting values belong to the object.
        inside = {f"self.{k}": value(v) for k, v in list(vars(me).items())[:8]} if hasattr(me, "__dict__") else {}
        steps.append(dict(line=frame.f_lineno, pointers=pointers, shape=shapes.draw(frame), calls=calls(frame, filename),
                          vars={k:value(v, k in stacks, k in indexed) for k,v in list(variables.items())[:60 if whole else 32]
                                if not k.startswith("__") and k != "self" and not (whole and (callable(v) or inspect.ismodule(v)))} | inside))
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
    return dict(steps=steps,shapes=shapes.shapes,result=result,error=error,truncated=truncated)


MOST = 400_000


def tally(fn, args, filename):
    """How many lines of the learner's code run for this input. None if it fails or needs too many."""
    n = 0

    def hook(frame, event, arg):
        nonlocal n
        if frame.f_code.co_filename != filename:
            return None
        if event == "line":
            n += 1
            if n > MOST:
                raise StepLimit()
        return hook

    sys.settrace(hook)
    try:
        fn(*args)
    except BaseException:
        return None
    finally:
        sys.settrace(None)
    return n if n <= MOST else None
