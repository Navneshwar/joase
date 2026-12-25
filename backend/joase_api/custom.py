"""Problems the learner adds. Tests are read as data and never run on this side."""
import ast
import json
import re
import uuid

TOPIC = "mine"
HINTS = ["What should your function give for the smallest possible input? Work it out by hand first.",
         "Solve one example on paper. Whatever you must remember after each step is what your variables should hold.",
         "Write the slow way that surely works. Then find the work it repeats, and keep that result instead of doing it again."]


NOISE = {"topics", "companies", "hint", "premium lock icon", "solved", "attempted", "description", "editorial", "solutions", "submissions"}
LEVELS = {"easy", "medium", "hard"}


def shape(note):
    """How a type hint like Optional[ListNode] or List[ListNode] is written in tests."""
    text = ast.unparse(note).replace("'", "") if note else ""
    if "ListNode" in text:
        return "lists" if text.lower().startswith("list[") else "list"
    return "tree" if "TreeNode" in text else None


HINTS_ALLOWED = {"List", "Optional", "Dict", "Set", "Tuple", "Any", "list", "dict", "set", "tuple", "int", "str", "float", "bool", "ListNode", "TreeNode"}


def hint(note):
    """Keeps a type hint only if it is made of known type names. Python would run anything else."""
    if note is None:
        return None
    if isinstance(note, ast.Constant) and isinstance(note.value, str):
        try:
            note = ast.parse(note.value, mode="eval").body
        except SyntaxError:
            return None
    for n in ast.walk(note):
        known = (isinstance(n, ast.Name) and n.id in HINTS_ALLOWED) or (isinstance(n, ast.Constant) and n.value is None)
        if not known and not isinstance(n, (ast.Subscript, ast.Tuple, ast.BinOp, ast.BitOr, ast.Load)):
            return None
    return note


def signature(text):
    """Accepts a plain function, or the class and method that coding sites give as a start."""
    # Sites explain ListNode and TreeNode in comments above the class.
    text = "\n".join(line for line in text.strip().splitlines() if not line.strip().startswith("#")).strip()
    for attempt in (text, text + "\n    pass", text + "\n        pass"):
        try:
            tree = ast.parse(attempt)
            break
        except SyntaxError:
            continue
    else:
        raise ValueError("The code should look like: def total(numbers, target):")
    found = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    if not found:
        raise ValueError("The code should look like: def total(numbers, target):")
    if len(found) != 1 or found[0].name == "__init__":
        raise ValueError("Give exactly one function. Problems that need a whole class are not supported yet.")
    fn = found[0]
    args = [a for a in fn.args.args if a.arg != "self"]
    if not args:
        raise ValueError("The function needs at least one input.")
    for a in args:
        a.annotation = hint(a.annotation)
    fn.returns = hint(fn.returns)
    typed = ", ".join(["self", *(ast.unparse(a) for a in args)]) + (f") -> {ast.unparse(fn.returns)}:" if fn.returns else "):")
    in_place = isinstance(fn.returns, ast.Constant) and fn.returns.value is None
    shapes = [shape(a.annotation) for a in args] + [shape(fn.returns)]
    notes = "# A list node has .val and .next\n" * any(s in ("list", "lists") for s in shapes) + "# A tree node has .val, .left and .right\n" * ("tree" in shapes)
    return fn.name, [a.arg for a in args], f"{notes}class Solution:\n    def {fn.name}({typed}\n        pass\n", [shape(a.annotation) for a in args], shape(fn.returns) or (in_place and shape(args[0].annotation)), in_place


class Words(ast.NodeTransformer):
    def visit_Name(self, node):
        words = {"true": True, "false": False, "null": None}
        return ast.Constant(words[node.id]) if node.id in words else node


def plain(node, where):
    try:
        value = ast.literal_eval(Words().visit(node))
        same = json.loads(json.dumps(value, allow_nan=False))
    except (ValueError, TypeError, SyntaxError, RecursionError):
        raise ValueError(f"{where}: use only numbers, text, True, False, None, lists and dictionaries.") from None
    if isinstance(value, dict) and same != value:
        raise ValueError(f"{where}: dictionary keys must be text.")
    return same


def given(call, names, where):
    found = dict(zip(names, call.args)) | {k.arg: k.value for k in call.keywords}
    if len(call.args) + len(call.keywords) != len(names) or set(found) != set(names):
        raise ValueError(f"{where} needs {len(names)} input{'s' * (len(names) != 1)}: {', '.join(names)}.")
    return [plain(found[n], where) for n in names]


def read_page(text, names):
    """Splits a pasted question into title, level, statement, examples and constraints."""
    text = text.replace("\r", "").replace("\u00a0", " ").replace("\u200b", "")
    head, *rest = re.split(r"(?im)^\s*constraints:?\s*$", text, maxsplit=1)
    limits = [re.sub(r"^\s*[-*\u2022]\s+", "", line).strip() for line in re.split(r"(?im)^\s*(?:follow[ -]?up|accepted|seen this question)", rest[0])[0].splitlines()] if rest else []
    story = re.split(r"(?im)^\s*(?:example(?: \d+)?:?\s*$|example \d+:|input:)", head, maxsplit=1)[0]
    lines, level, title = [], "own", ""
    for line in story.strip().splitlines():
        word = line.strip().lower()
        if word in LEVELS and level == "own":
            level = word
        elif word not in NOISE:
            lines.append(line.rstrip())
    if level != "own" and lines:
        title = lines.pop(0).strip()
    examples = []
    pattern = r"(?is)input:\s*(.+?)\s*output:\s*(.+?)\s*(?=explanation:|example \d+|input:|\Z)(?:explanation:\s*(.+?)\s*(?=example \d+|input:|\Z))?"
    for number, (inputs, output, why) in enumerate(re.findall(pattern, head), 1):
        where = f"Example {number}"
        try:
            call = ast.parse(f"f({' '.join(inputs.split())})", mode="eval").body
            answer = ast.parse(" ".join(output.split()), mode="eval").body
        except SyntaxError:
            raise ValueError(f"{where} could not be read. Its input should look like: nums = [2, 7], target = 9") from None
        examples.append(dict(args=given(call, names, where), expected=plain(answer, where), why=" ".join(why.split())))
    return title, level, "\n\n".join(b.strip() for b in "\n".join(lines).split("\n\n") if b.strip()), examples, [x for x in limits if x]


def cases(text, function, names):
    tests = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.strip().startswith("#"):
            continue
        where = f"Test line {number}"
        try:
            node = ast.parse(line.strip(), mode="eval").body
        except SyntaxError:
            node = None
        if not (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq)
                and isinstance(node.left, ast.Call) and isinstance(node.left.func, ast.Name)):
            raise ValueError(f"{where} should look like: {function}({', '.join(names)}) == answer")
        call = node.left
        if call.func.id != function:
            raise ValueError(f"{where} calls {call.func.id}, but your function is {function}.")
        tests.append(dict(args=given(call, names, where), expected=plain(node.comparators[0], where)))
    return tests


def build(title, statement, code, tests, link, any_order):
    if link and not link.startswith("https://"):
        raise ValueError("The link should start with https://")
    function, names, starter, kinds, nodes_out, in_place = signature(code)
    found, level, story, examples, limits = read_page(statement, names)
    title = title.strip() or found
    if not title or not story:
        raise ValueError("Give the problem a title and a description.")
    extra = cases(tests, function, names)
    if not examples:
        examples, extra = [dict(t, why="") for t in extra[:2]], extra[2:]
    if not examples:
        raise ValueError("No examples found. Paste them with Input: and Output:, or write tests, one per line.")
    every = [dict(args=t["args"], expected=t["expected"], visible=True) for t in examples] + [dict(t, visible=False) for t in extra]
    if any_order and not all(isinstance(t["expected"], list) for t in every):
        raise ValueError("Any order only makes sense when every answer is a list.")
    return dict(id=f"mine-{uuid.uuid4().hex[:12]}", title=title, topic=TOPIC, order=0, difficulty=level, statement=story,
                examples=[dict(input=t["args"], output=t["expected"], why=t["why"]) for t in examples], constraints=limits,
                function=function, params=names, kinds=kinds if any(kinds) else None, nodes_out=bool(nodes_out), starter=starter, solution="",
                compare="mutated_first_arg" if in_place else "return_unordered" if any_order else "return",
                tests=every, mistakes=[], hints=HINTS, link=dict(title="Open the original", url=link) if link else None)
