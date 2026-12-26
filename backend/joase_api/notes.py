"""Quick notes from class. The AI turns hasty words into a full question, and the learner has the last word."""
import ast
import asyncio
import json
import keyword
import re
from typing import Literal

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import ai, custom, runner, style
from .db import settings

BUDGET = 150  # the first answer also waits for the model to load from the drive
TEXT = dict(type="string")
TYPES = ["int", "float", "str", "bool", "List[int]", "List[str]", "List[float]", "List[bool]", "List[List[int]]", "List[List[str]]", "Optional[ListNode]", "Optional[TreeNode]"]
PYTHON = ai.schema(dict(title=TEXT, statement=TEXT, function=TEXT,
                        inputs=dict(type="array", items=ai.schema(dict(name=TEXT, type=dict(enum=TYPES)))), returns=dict(enum=TYPES),
                        examples=dict(type="array", items=ai.schema(dict(values=dict(type="array", items=TEXT), output=TEXT, why=TEXT))), limits=dict(type="array", items=TEXT)))
SQL = ai.schema(dict(title=TEXT, question_in_plain_words=TEXT,
                     tables=dict(type="array", items=ai.schema(dict(name=TEXT, columns=dict(type="array", items=ai.schema(dict(name=TEXT, type=dict(enum=["INT", "TEXT", "REAL"])))),
                                                                   rows=dict(type="array", items=dict(type="array", items=dict(type=["string", "number", "null"])))))),
                     answer=TEXT))
RULES = ("A student typed these notes very fast while a professor dictated a question. They hold typos, missing words and short forms. "
         "Write the complete question the professor most likely meant. Correct the spelling. Use simple, exact English. "
         "Say what the input is, what to return, and what to do in edge cases such as empty input. Do not solve it and do not give hints. "
         "Write only the question itself: never mention the student, the notes or the professor. The title is a short name of the task. ")
FOR_PYTHON = RULES + ("Choose a short snake_case function name and clear input names. "
                      "Everything the notes name as given, such as k or a target, is an input of its own. If the answer is one number, returns is int and not a list. The function always returns its answer, also when the notes say print. "
                      "For a linked list use the type Optional[ListNode] and for a tree Optional[TreeNode], and write their values as a list like [1, 2, 3]. "
                      "Give two or three small examples, the ones from the notes first. In an example, values holds one text per input in the same order, for example [\"[2, 7]\", \"9\"]. "
                      "Output is only the value, for example [0, 1]. Text values need quotes. Work out every output with care. Put limits such as 1 <= len(nums) in limits.")
FOR_SQL = RULES + ("It is an SQL question. Create the tables it needs, with 5 to 8 varied sample rows each, so that some rows match and some do not. "
                   "In question_in_plain_words write two or three English sentences: name the tables and say which columns to return. No SQL there, and never ask to create or fill tables. In answer write one correct SQLite query for it.")
SQL_WORDS = re.compile(r"(?i)\b(sql|dbms|quer(?:y|ies)|qry|tables?|tbls?|cols?|columns?|joins?|group by|having|select|emps?|employees?|sal|salr?y|salar(?:y|ies)|dep(?:t|ts|tid|artments?)|cust(?:omers?)?|orders?|foreign key|primary key)\b")


class Note(BaseModel):
    text: str = Field(max_length=20000)


class Draft(BaseModel):
    kind: Literal["auto", "python", "sql"] = "auto"
    again: bool = False


def guess(text):
    found = {w.lower() for w in SQL_WORDS.findall(re.sub(r"(?i)\b(hash|dp|look ?up) tables?\b", "", text))}
    # One of these words is enough. Of the others, such as order or salary, it takes two.
    return "sql" if len(found) >= 2 or found & {"sql", "query", "qry", "table", "tables", "tbl", "tbls"} else "python"


def name(text, other):
    text = re.sub(r"\W+", "_", text.strip()).strip("_")
    return text if text.isidentifier() and not keyword.iskeyword(text) else other


def literal(text, kind):
    """Small models write a value in many ways: nums = [2, 7], true, or a word without quotes."""
    text = re.sub(r"^\s*[A-Za-z_]\w*\s*=\s*", "", text.strip().rstrip("."))
    try:
        value = custom.plain(ast.parse(text, mode="eval").body, "Example")
    except (SyntaxError, ValueError):
        if kind == "bool" and text.lower().strip("\"'") in ("yes", "no"):
            return True, text.lower().strip("\"'") == "yes"
        if kind != "str" or not text:
            return False, None
        value = text.strip("\"'")
    if kind == "bool" and not isinstance(value, bool):
        word = str(value).strip().lower()
        return word in ("yes", "no", "true", "false"), word in ("yes", "true")
    if kind == "str":
        return True, value if isinstance(value, str) else text
    if kind.startswith(("List", "Optional")) and not isinstance(value, list):
        return (value is None), []
    if kind in ("int", "float") and not isinstance(value, (int, float)):
        return False, None
    return True, value


async def second_opinion(model, code, statement):
    """A solution by the AI. It is only used to point at example answers that look wrong."""
    text = await ai.chat(model, f"Complete this Python code.\n\n{statement}\n\n{code}\n\nReply with only the finished class in a code block.", length=700, budget=BUDGET, heat=0)
    found = re.search(r"```(?:\w+)?\n(.*?)(?:```|\Z)", text, re.S)
    return found[1] if found else text


def python_form(d, notes=""):
    linked = re.search(r"(?i)\bl\w*n\w*k\w*[ -]*l\w*s\w*t", notes)
    tree = re.search(r"(?i)\b(b(?:inary|in|inry)? ?tree|bst)\b", notes)
    node = "Optional[ListNode]" if linked else "Optional[TreeNode]" if tree else None
    names, output = [], d["returns"]
    for i, x in enumerate(d["inputs"][:6]):
        n, kind = name(x["name"], f"value{i + 1}"), x["type"]
        # The notes say linked list or tree, but small models often answer with a plain list.
        if node and i == 0 and kind in ("str", "List[int]", "List[str]"):
            output = node if output == kind else output
            kind = node
        if kind.startswith("Optional") and not node:
            # No list or tree of nodes was mentioned, so go by the values in the examples.
            seen = [v for ok, v in (literal(e["values"][i], "") for e in d["examples"] if len(e["values"]) > i) if ok]
            kind = style.kind(seen) if seen else "List[int]"
        names.append((n if n not in [m for m, _ in names] else f"{n}{i + 1}", kind))
    names = names or [("values", "List[int]")]
    function = name(d["function"], "solve")
    good, unread = [], 0
    for x in d["examples"][:4]:
        given, extra = x["values"], len(x["values"]) - len(names)
        wide = [i for i, (_, t) in enumerate(names) if t.startswith(("List", "Optional"))]
        if extra > 0 and len(wide) == 1:
            # [1, 2, 3] was written as three texts. Put it together again.
            i = wide[0]
            parts = given[i:i + extra + 1]
            if any("," in part for part in parts):
                parts = ["[" + part.strip().strip("[]") + "]" for part in parts]
            given = [*given[:i], "[" + ", ".join(parts) + "]", *given[i + extra + 1:]]
        elif extra > 0 and [t for _, t in names] == ["str"]:
            given = ["".join(v.strip("\"'") for v in given)]  # one text was written letter by letter
        values = [literal(v, t) for v, (_, t) in zip(given, names)]
        ok, answer = literal(x["output"], output)
        if len(given) != len(names) or not all(fine for fine, _ in values):
            unread += 1
        elif [v for _, v in values] not in [args for args, *_ in good]:
            good.append(([v for _, v in values], answer, " ".join(x["why"].split()), ok))
    # The examples show a list of lists although the type says otherwise.
    for i, (n, t) in enumerate(names):
        if t.startswith("List") and good:
            names[i] = n, style.kind([args[i] for args, *_ in good])
    code = f"class Solution:\n    def {function}(self, {', '.join(f'{n}: {t}' for n, t in names)}) -> {output}:"
    return dict(kind="python", title=tidy(d["title"]), statement=re.split(r"(?im)^\s*(?:example|constraints|input:)", d["statement"], maxsplit=1)[0].strip() or d["title"], code=code, tests="", tables="", answer=""), names, good, unread, [x.strip() for x in d["limits"] if x.strip()]


def tidy(title):
    title = title.strip()[:120]
    return title.replace("_", " ").title() if "_" in title else title


def page(form, names, examples, limits):
    """Writes the examples below the text, the way coding sites do."""
    text = form["statement"]
    for i, (args, answer, why, *_) in enumerate(examples, 1):
        text += f"\n\nExample {i}:\nInput: {', '.join(f'{n} = {v!r}' for (n, _), v in zip(names, args))}\nOutput: {answer!r}" + (f"\nExplanation: {why}" if why else "")
    if limits:
        text += "\n\nConstraints:\n" + "\n".join(limits)
    return dict(form, statement=text)


async def python_question(model, d, notes):
    form, names, examples, unread, limits = python_form(d, notes)
    whole = page(form, names, examples, limits)
    warnings, worked_out = [], []
    if not examples:
        warnings.append("No example could be read. Add at least one, like the grey text shows.")
    else:
        warnings.append("The AI worked out the example answers. Check each one, because your code is tested against them.")
        try:
            p = custom.build(whole["title"], whole["statement"], whole["code"], "", "", False)
            code = await second_opinion(model, p["starter"], whole["statement"])
            for i, x in enumerate(p["examples"], 1):
                found, broken, _ = await run_in_threadpool(runner.answer, code, p["function"], x["input"], p["compare"], p["kinds"], p["nodes_out"], careful=True)
                args, _, why, known = examples[i - 1]
                if not known:
                    worked_out.append(None if broken or found is None else (args, found, why, True))
                    continue
                worked_out.append(examples[i - 1])
                if not broken and found != x["output"]:
                    warnings.append(f"Look at example {i} again: a quick solution gives {found!r}, not {x['output']!r}. One of the two is wrong.")
        except (ValueError, httpx.HTTPError):
            pass
        # An answer the AI wrote in a way nobody can read is replaced by what its quick solution gives.
        kept = [x for x in worked_out or examples if x and x[3]]
        unread += len(examples) - len(kept)
        guessed = [i for i, x in enumerate(kept, 1) if not any(x is y for y in examples)]
        if guessed:
            warnings.append(f"The answer of example {', '.join(map(str, guessed))} comes from a quick solution by the AI, so check it with care.")
        whole = page(form, names, kept, limits)
    if unread:
        warnings.append(f"{unread} example{'s' * (unread > 1)} could not be read and {'were' if unread > 1 else 'was'} left out.")
    return whole, warnings


def quote(v):
    return "NULL" if v is None else str(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else "'" + str(v).replace("'", "''") + "'"


def sql_form(d):
    text = []
    made = set()
    for t in d["tables"][:6]:
        table = name(t["name"], "Item")
        if table.lower() in made:
            continue
        made.add(table.lower())
        columns = [(name(c["name"], f"column{i + 1}"), c["type"]) for i, c in enumerate(t["columns"])]
        # Small models write the word NULL when they mean a missing value. An empty text stays a text.
        rows = [[None if v == "NULL" else v for v in row] for row in t["rows"] if len(row) == len(columns)][:30]
        text.append(f"CREATE TABLE {table} ({', '.join(' '.join(c) for c in columns)});")
        if rows:
            text.append(f"INSERT INTO {table} VALUES\n" + ",\n".join("  (" + ", ".join(map(quote, row)) + ")" for row in rows) + ";")
    form = dict(kind="sql", title=tidy(d["title"]), statement=d["statement"].strip(), code="", tests="", tables="\n".join(text), answer=d["answer"].strip())
    warnings = ["The AI wrote the tables and the model answer. If your query fails although it looks right, check the model answer."]
    try:
        custom.build_sql(form["title"], form["statement"], form["tables"], form["answer"])
    except ValueError as exc:
        warnings.append(f"This still needs a change: {exc}")
    return form, warnings


def plain_form(text, kind):
    """Without the AI, the notes themselves become the text."""
    first, *_ = [line.strip() for line in text.splitlines() if line.strip()] or [""]
    return dict(kind=kind, title=first[:60], statement=text.strip(), code="" if kind == "sql" else "def solve(values):", tests="", tables="", answer="")


async def draft(model, text, kind, again=False):
    prompt, schema = (FOR_SQL, SQL) if kind == "sql" else (FOR_PYTHON, PYTHON)
    for heat in (.6, .7) if again else (0, .4, .7):
        try:
            d = json.loads(await ai.chat(model, f"{prompt}\n\nNotes:\n{text}", schema, length=1400, budget=BUDGET, heat=heat))
            d["statement"] = d.pop("question_in_plain_words", d.get("statement", ""))
            if len(d["statement"].split()) < 4 or re.match(r"(?i)\s*(select|with|def|class)\b", d["statement"]):
                # The model wrote a solution or only a name. Better the learner's own words than that.
                if heat < .7:
                    continue
                d["statement"] = text
            if kind == "python" and heat == 0 and not python_form(d, text)[2]:
                continue
            return await run_in_threadpool(sql_form, d) if kind == "sql" else await python_question(model, d, text)
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return None


def add(app, store):
    def read(db, nid):
        r = db.execute("SELECT * FROM notes WHERE id=?", (nid,)).fetchone()
        if r is None:
            raise HTTPException(404, "Note not found.")
        return dict(r)

    @app.get("/api/notes")
    def every():
        with store.connect() as db:
            return [dict(r) for r in db.execute("SELECT * FROM notes ORDER BY id DESC")]

    @app.post("/api/notes")
    def create(body: Note):
        with store.connect() as db:
            return read(db, db.execute("INSERT INTO notes(text) VALUES(?)", (body.text,)).lastrowid)

    @app.put("/api/notes/{nid}")
    def change(nid: int, body: Note):
        with store.connect() as db:
            read(db, nid)
            db.execute("UPDATE notes SET text=? WHERE id=?", (body.text, nid))
            return read(db, nid)

    @app.delete("/api/notes/{nid}")
    def delete(nid: int):
        with store.connect() as db:
            read(db, nid)
            db.execute("DELETE FROM notes WHERE id=?", (nid,))
        return dict(ok=True)

    @app.post("/api/notes/{nid}/draft")
    async def make(nid: int, body: Draft):
        with store.connect() as db:
            text, cfg = read(db, nid)["text"], settings(db)
        if not text.strip():
            raise HTTPException(422, "Write something first.")
        kind = guess(text) if body.kind == "auto" else body.kind
        made = None
        if cfg["ai"] and cfg["chat_model"]:
            try:
                made = await asyncio.wait_for(draft(cfg["chat_model"], text, kind, body.again), 2 * BUDGET)
            except (httpx.HTTPError, TimeoutError):
                pass
        if made:
            return dict(form=made[0], warnings=made[1], ai=True)
        return dict(form=plain_form(text, kind), warnings=["The AI is not available, so your notes are copied as they are. Fill in the rest yourself."], ai=False)
