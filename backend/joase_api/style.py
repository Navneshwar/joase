"""Shows our own problems in the class Solution form that coding sites use."""
import ast
import re


def kind(values):
    values = [v for v in values if v is not None]
    if not values:
        return "int"
    if all(isinstance(v, bool) for v in values):
        return "bool"
    if all(isinstance(v, list) for v in values):
        inner = [x for v in values for x in v]
        kinds = {kind([x]) for x in inner if x is not None}
        return f"List[{kinds.pop() if len(kinds) == 1 else kind(inner) if all(isinstance(x, list) for x in inner) and inner else 'Any' if kinds else 'int'}]"
    return {str: "str", int: "int", float: "float"}.get(type(values[0]), "Any")


NOTES = {"list": "# A list node has .val and .next\n", "tree": "# A tree node has .val, .left and .right\n"}
HINT = {"list": "Optional[ListNode]", "tree": "Optional[TreeNode]", "lists": "List[Optional[ListNode]]"}


def solution(code, tests, kinds=None, nodes_out=None):
    """Turns one plain function into a typed method."""
    fn = next(n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef))
    names = [a.arg for a in fn.args.args]
    kinds = kinds or [None] * len(names)
    typed = [f"{n}: {HINT.get(kinds[i]) or kind([t['args'][i] for t in tests])}" for i, n in enumerate(names)]
    back = HINT[nodes_out] if nodes_out else kind([t["expected"] for t in tests])
    head = f"def {fn.name}({', '.join(['self', *typed])}) -> {back}:"
    lines = code.rstrip().splitlines()
    one_line = fn.body[0].lineno == fn.lineno
    inside = ["    " + ast.unparse(s) for s in fn.body] if one_line else lines[fn.lineno:]
    # A method calls itself through self.
    inside = [re.sub(rf"(?<![\w.]){fn.name}\(", f"self.{fn.name}(", line) for line in inside]
    body = lines[:fn.lineno-1] + [head] + inside
    seen = {k.replace("lists", "list") for k in [*kinds, nodes_out] if k}
    return "".join(NOTES[k] for k in sorted(seen)) + "class Solution:\n" + "\n".join("    " + line if line else line for line in body) + "\n", names
