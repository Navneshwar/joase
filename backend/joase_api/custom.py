"""Problems the learner adds. Tests are read as data and never run on this side."""
import ast
import json
import random
import re
import sqlite3
import time
import uuid

from . import runner, sql

TOPIC = "mine"
HINTS = ["What should your function give for the smallest possible input? Work it out by hand first.",
         "Solve one example on paper. Whatever you must remember after each step is what your variables should hold.",
         "Write the slow way that surely works. Then find the work it repeats, and keep that result instead of doing it again."]

SQL_HINTS = ["Which tables hold the columns you need, and what does one row of the answer stand for?",
             "Build it in steps: first FROM and JOIN, then WHERE, then GROUP BY. Run it after each step.",
             "Compare your rows with the expected ones. Too many rows usually means a join that repeats them. Missing rows often come from NULL or from JOIN where LEFT JOIN is needed."]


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


def filled(text):
    """Puts pass into every empty method. Sites leave the bodies out."""
    lines = [line for line in text.splitlines() if line.strip()]
    deep = [len(line) - len(line.lstrip()) for line in lines] + [0]
    out = []
    for i, line in enumerate(lines):
        out.append(line)
        if line.rstrip().endswith(":") and deep[i + 1] <= deep[i]:
            out.append(" " * (deep[i] + 4) + "pass")
    return "\n".join(out)


def design(made):
    """A question that asks for a whole class. Its tests are a list of calls and a list of their values, as on LeetCode."""
    methods = []
    for fn in (n for n in made.body if isinstance(n, ast.FunctionDef)):
        args = [a for a in fn.args.args if a.arg != "self"]
        for a in args:
            a.annotation = hint(a.annotation)
        back = hint(fn.returns)
        methods.append(f"    def {fn.name}({', '.join(['self', *map(ast.unparse, args)])}){f' -> {ast.unparse(back)}' if back else ''}:\n        pass\n")
    return made.name, ["calls", "values"], f"class {made.name}:\n" + "\n".join(methods), "design", None, False


def read_calls(text, name):
    """Reads the two lists of a design question, one after the other."""
    text, found = text.strip(), []
    try:
        while text and len(found) < 2:
            value, end = json.JSONDecoder().raw_decode(text)
            found.append(value)
            text = text[end:].lstrip(" \n,")
    except ValueError:
        found = []
    if len(found) != 2 or text or not all(isinstance(v, list) for v in found) or len(found[0]) != len(found[1]) or not all(isinstance(v, list) for v in found[1]) or found[0][:1] != [name]:
        raise ValueError(f'The input should be two lists of equal length, like: ["{name}", "add"] and [[], [5]]')
    return found


def read_design(head, name):
    examples = []
    pattern = r"(?is)input:?\s*(\[.+?)\s*output:?\s*(\[.+?)\s*(?=explanation|example \d+|\Z)(?:explanation:?\s*(.+?)\s*(?=example \d+|\Z))?"
    for inputs, output, why in re.findall(pattern, head):
        calls = read_calls(inputs, name)
        try:
            expected = json.loads(output)
        except ValueError:
            raise ValueError("The output should be a list with one answer per call, and null where there is none.") from None
        if not isinstance(expected, list) or len(expected) != len(calls[0]):
            raise ValueError("The output needs one answer per call.")
        examples.append(dict(args=calls, expected=expected, why=" ".join(why.split())))
    return examples


def signature(text):
    """Accepts a plain function, or the class and method that coding sites give as a start."""
    # Sites explain ListNode and TreeNode in comments above the class.
    text = "\n".join(line for line in text.strip().splitlines() if not line.strip().startswith("#")).strip()
    for attempt in (text, filled(text)):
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
    made = next((n for n in tree.body if isinstance(n, ast.ClassDef) and n.name != "Solution" and any(isinstance(f, ast.FunctionDef) and f.name == "__init__" for f in n.body)), None)
    if made:
        return design(made)
    if len(found) != 1:
        raise ValueError("Give one function, or one class with an __init__ if the question asks you to design a class.")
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


def read_input(text, names):
    """Reads `nums = [2, 7], target = 9`. With one input, the bare value is enough."""
    try:
        call = ast.parse(f"f({text.strip()})", mode="eval").body
    except SyntaxError:
        raise ValueError(f"Write the input like this: {', '.join(f'{n} = ...' for n in names)}") from None
    return given(call, names, "Your input")


def read_page(text, names, made=None):
    """Splits a pasted question into title, level, statement, examples and constraints."""
    text = text.replace("\r", "").replace("\u00a0", " ").replace("\u200b", "")
    head, *rest = re.split(r"(?im)^\s*constraints:?\s*$", text, maxsplit=1)
    limits = [re.sub(r"^\s*[-*\u2022]\s+", "", line).strip() for line in re.split(r"(?im)^\s*(?:follow[ -]?up|accepted|seen this question)", rest[0])[0].splitlines()] if rest else []
    story = re.split(r"(?im)^\s*(?:example(?: \d+)?:?\s*$|example \d+:|input:|input\s*$)", head, maxsplit=1)[0]
    lines, level, title = [], "own", ""
    for line in story.strip().splitlines():
        word = line.strip().lower()
        if word in LEVELS and level == "own":
            level = word
        elif word not in NOISE:
            lines.append(line.rstrip())
    if level != "own" and lines:
        title = lines.pop(0).strip()
    if made:
        return title, level, "\n\n".join(b.strip() for b in "\n".join(lines).split("\n\n") if b.strip()), read_design(head, made), [x for x in limits if x]
    examples = []
    pattern = r"(?is)input:\s*(.+?)\s*output:\s*(.+?)\s*(?=explanation:|example \d+|input:|\Z)(?:explanation:\s*(.+?)\s*(?=example \d+|input:|\Z))?"
    for number, (inputs, output, why) in enumerate(re.findall(pattern, head), 1):
        where = f"Example {number}"
        try:
            # Brackets allow line breaks, and spaces inside of quotes stay as they are.
            call = ast.parse(f"f({inputs})", mode="eval").body
            answer = ast.parse(f"({output.strip()})", mode="eval").body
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


def relations(tables, data, declared=()):
    """(child table, column, parent table, column) where every child value exists in the parent, such as orders.guest_id and guests.id."""
    links = list(declared)
    for child in tables:
        for i, (c, _) in enumerate(child["columns"]):
            values = {row[i] for row in data[child["name"]]} - {None}
            for parent in tables:
                for k, (p, _) in enumerate(parent["columns"]):
                    named = c.lower() == p.lower() or (p.lower() == "id" and c.lower() != "id" and c.lower().endswith("id"))
                    theirs = [row[k] for row in data[parent["name"]]]
                    if (child is not parent or i != k) and named and values and values <= set(theirs) and len(set(theirs)) == len(theirs):
                        links.append((child["name"], i, parent["name"], k))
    return links


def foreign_keys(db, tables):
    """The links that the tables themselves declare with REFERENCES."""
    places = {t["name"].lower(): (t["name"], [c.lower() for c, _ in t["columns"]]) for t in tables}
    links = []
    for t in tables:
        for _, _, parent, column, target, *_ in db.execute(f"PRAGMA foreign_key_list({sql.quoted(t['name'])})").fetchall():
            if parent.lower() not in places:
                continue
            name, columns = places[parent.lower()]
            if target is None:  # REFERENCES Guest without a column means its primary key
                target = next((c[1] for c in db.execute(f"PRAGMA table_info({sql.quoted(name)})") if c[5]), "")
            if target.lower() in columns:
                links.append((t["name"], places[t["name"].lower()][1].index(column.lower()), name, columns.index(target.lower())))
    return links


def whole(data, links):
    """Drops rows that point to a row which was left out, or a right query could look wrong."""
    changed = True
    while changed:
        changed = False
        for child, i, parent, k in links:
            there = {row[k] for row in data[parent]} | {None}
            kept = [row for row in data[child] if row[i] in there]
            changed |= len(kept) != len(data[child])
            data[child] = kept
    return data


def build_sql(title, statement, tables, answer, link="", any_order=True):
    """The learner gives tables with rows and a query that is right. More tests come from leaving rows out."""
    title, statement, answer = title.strip(), statement.strip(), answer.strip()
    if not title or not statement:
        raise ValueError("Give the problem a title and a description.")
    if not answer:
        raise ValueError("Add a query that gives the right answer. JOASE compares your own query with it.")
    db = sqlite3.connect(":memory:")
    try:
        db.set_authorizer(sql.guard)
        limit = time.monotonic() + 3
        db.set_progress_handler(lambda: time.monotonic() > limit, 10000)
        db.executescript(tables)
        found = [dict(name=n, columns=[[c[1], c[2] or "TEXT"] for c in db.execute(f"PRAGMA table_info({sql.quoted(n)})")], note="", create=made)
                 for n, made in db.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
        # Values stay exactly as they are, and columns that SQLite works out itself are left out.
        data = {t["name"]: [[v.decode("utf8", "replace") if isinstance(v, bytes) else v for v in row]
                            for row in db.execute(f"SELECT {', '.join(sql.quoted(c) for c, _ in t['columns'])} FROM {sql.quoted(t['name'])}")] for t in found}
        declared = foreign_keys(db, found)
    except sqlite3.Error as exc:
        raise ValueError(f"The tables have an error: {exc}") from None
    finally:
        db.close()
    if not found:
        raise ValueError("Create at least one table, like: CREATE TABLE Guest (id INT, name TEXT);")
    if any(len(rows) > 500 for rows in data.values()):
        raise ValueError("Use at most 500 rows per table.")
    pick = random.Random(7)
    links = relations(found, data, declared)
    sets = [data, {n: [] for n in data}] + [whole({n: [row for row in rows if pick.random() < .7] for n, rows in data.items()}, links) for _ in range(6)]
    tests, columns = [], []
    # In a process of its own, because a wrong query can run for ever.
    shown = runner.replay(answer, "query", [data], tables=found)
    if shown.get("error"):
        raise ValueError(f"The right answer has an error: {shown['error']}")
    columns = shown["stages"][-1]["columns"]
    for rows in sets:
        if any(t["args"] == [rows] for t in tests):
            continue
        expected, broken, _ = runner.answer(answer, "query", [rows], tables=found)
        if broken:
            raise ValueError(f"The right answer has an error: {broken['error']}")
        tests.append(dict(args=[rows], expected=expected, visible=not tests))
    ordered = not any_order or any(word == "ORDER BY" for word, *_ in sql.clauses(sql.named(sql.statements(answer)[-1])[2]))
    return dict(id=f"mine-{uuid.uuid4().hex[:12]}", title=title, topic=TOPIC, order=0, difficulty="own", statement=statement,
                examples=[dict(input=tests[0]["args"], output=tests[0]["expected"], why="")], constraints=[], function="query", params=[], tables=found, columns=columns,
                setup=tables, starter="-- Write your query here\n", solution=answer, compare="rows_in_order" if ordered else "rows", tests=tests, mistakes=[], hints=SQL_HINTS,
                link=dict(title="Open the original", url=link) if link else None)


def source(p):
    """The form a problem was made from, so that it can be changed later."""
    link = (p.get("link") or {}).get("url", "")
    if p.get("tables"):
        return dict(kind="sql", title=p["title"], link=link, statement=p["statement"], code="", tests="", tables=p["setup"], answer=p["solution"], any_order=p["compare"] == "rows")
    text = p["statement"]
    if p["difficulty"] != "own":
        text = f"{p['title']}\n{p['difficulty'].title()}\n{text}"
    for i, x in enumerate(p["examples"], 1):
        if p.get("kinds") == "design":
            text += f"\n\nExample {i}:\nInput\n{json.dumps(x['input'][0])}\n{json.dumps(x['input'][1])}\nOutput\n{json.dumps(x['output'])}" + (f"\nExplanation\n{x['why']}" if x["why"] else "")
            continue
        text += f"\n\nExample {i}:\nInput: {', '.join(f'{n} = {v!r}' for n, v in zip(p['params'], x['input']))}\nOutput: {x['output']!r}" + (f"\nExplanation: {x['why']}" if x["why"] else "")
    if p.get("constraints"):
        text += "\n\nConstraints:\n" + "\n".join(p["constraints"])
    tests = [t for t in p["tests"] if not t["visible"]]
    return dict(kind="python", title=p["title"], link=link, statement=text, code=p["starter"], tables="", answer="", any_order=p["compare"] == "return_unordered",
                tests="\n".join(f"{p['function']}({', '.join(map(repr, t['args']))}) == {t['expected']!r}" for t in tests))


def build(title, statement, code, tests, link, any_order, kind="python", tables="", answer=""):
    if kind == "sql":
        if link and not link.startswith("https://"):
            raise ValueError("The link should start with https://")
        return build_sql(title, statement, tables, answer, link, any_order)
    if link and not link.startswith("https://"):
        raise ValueError("The link should start with https://")
    function, names, starter, kinds, nodes_out, in_place = signature(code)
    found, level, story, examples, limits = read_page(statement, names, function if kinds == "design" else None)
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
                function=function, params=names, kinds=kinds if kinds == "design" or any(kinds) else None, nodes_out=bool(nodes_out), starter=starter, solution="",
                compare="mutated_first_arg" if in_place else "return_unordered" if any_order else "return",
                tests=every, mistakes=[], hints=HINTS, link=dict(title="Open the original", url=link) if link else None)
