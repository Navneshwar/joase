"""Is a made-up input allowed? Reads the limits of a question and the habits all of its tests share."""
import ast
import re

RAISED = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")


def plain(text):
    """1 ≤ n ≤ 2 · 10⁵ becomes 1 <= n <= 2 * 10**5."""
    text = text.replace("≤", "<=").replace("≥", ">=").replace("·", "*").replace("−", "-").rstrip(".")
    text = re.sub("[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda m: "**" + m[0].translate(RAISED), text)
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)


class Unknown(Exception):
    pass


def values(node, given):
    """All values an expression can stand for: prices[i] means every price."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return [node.value]
    if isinstance(node, ast.Name) and node.id in given:
        return [given[node.id]]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return [-v for v in values(node.operand, given)]
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mult, ast.Add, ast.Sub, ast.Pow)):
        a, b = values(node.left, given), values(node.right, given)
        if len(a) == len(b) == 1 and all(type(v) in (int, float) and abs(v) <= 10**18 for v in a + b) and (not isinstance(node.op, ast.Pow) or 0 <= b[0] <= 64):
            return [{ast.Mult: lambda x, y: x * y, ast.Add: lambda x, y: x + y, ast.Sub: lambda x, y: x - y, ast.Pow: lambda x, y: x**y}[type(node.op)](a[0], b[0])]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "len" and len(node.args) == 1:
        return [len(v) for v in values(node.args[0], given)]
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Name) and node.slice.id not in given:
        return [x for v in values(node.value, given) for x in v]
    raise Unknown


def holds(node, given):
    if isinstance(node, ast.Tuple):
        return all(holds(n, given) for n in node.elts if isinstance(n, ast.Compare))
    if not isinstance(node, ast.Compare):
        raise Unknown
    sides = [values(n, given) for n in [node.left, *node.comparators]]
    checks = {ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b}
    if any(type(op) not in checks for op in node.ops) or any(len(a) > 1 and len(b) > 1 for a, b in zip(sides, sides[1:])):
        raise Unknown
    return all(checks[type(op)](x, y) for op, a, b in zip(node.ops, sides, sides[1:]) for x in a for y in b)


def shape(v):
    """The type of a value, deep enough to tell [[1]] from [1]. An empty list fits every list."""
    if isinstance(v, list):
        inner = {shape(x) for x in v}
        return ("list", frozenset(inner))
    return type(v).__name__


def fits(mine, known):
    if isinstance(mine, tuple):
        inside = {x for k in known if isinstance(k, tuple) for x in k[1]}
        return any(isinstance(k, tuple) for k in known) and all(fits(x, inside) for x in mine[1])
    return mine in known


def flat(v):
    return isinstance(v, list) and all(type(x) in (int, float, str) for x in v) and len({type(x) for x in v}) <= 1


# Each habit: which values can show it, whether one does, and the sentence for one that does not.
HABITS = [
    (lambda v: isinstance(v, (list, str)), lambda v: len(v) > 0, "{} is never empty here."),
    (lambda v: flat(v) and len(v) > 2, lambda v: v == sorted(v), "{} is always sorted here."),
    (lambda v: flat(v) and len(v) > 2, lambda v: v == sorted(v, reverse=True), "{} always goes from large to small here."),
    (lambda v: flat(v) and len(v) > 1, lambda v: len(set(v)) == len(v), "{} never holds the same value twice here."),
    (lambda v: isinstance(v, list) and len(v) > 1 and all(isinstance(x, list) for x in v), lambda v: len({len(x) for x in v}) == 1, "All rows of {} have the same length here."),
    (lambda v: type(v) is int, lambda v: v >= 0, "{} is never negative here."),
    (lambda v: type(v) is int, lambda v: v > 0, "{} is always at least 1 here."),
    (lambda v: isinstance(v, str), lambda v: v == v.lower(), "{} has no capital letters here."),
]


def objection(p, args):
    """Why this input is not allowed, as a sentence, or None."""
    tests = [t["args"] for t in p["tests"]]
    for text in p.get("constraints", []):
        try:
            tree = ast.parse(plain(text), mode="eval").body
            # A rule that does not even hold for the real tests was read wrongly.
            if all(holds(tree, dict(zip(p["params"], t))) for t in tests) and not holds(tree, dict(zip(p["params"], args))):
                return f"This input breaks a limit of the question: {text}"
        except (SyntaxError, Unknown, TypeError, ValueError, OverflowError):
            continue
    for i, (name, mine) in enumerate(zip(p["params"], args)):
        known = [t[i] for t in tests]
        if not fits(shape(mine), {shape(v) for v in known}):
            return f"{name} has a different type here. Look at the examples."
        # A written limit for this size or number knows better than a habit.
        ruled = [text for text in p.get("constraints", []) if re.search(rf"\b{re.escape(name)}\b(?!\[)", text)]
        for applies, has, words in HABITS:
            if ruled and ("empty" in words or "negative" in words or "at least" in words):
                continue
            seen = [v for v in known if applies(v)]
            if len(seen) >= 4 and all(map(has, seen)) and applies(mine) and not has(mine):
                return words.format(name)
    return None
