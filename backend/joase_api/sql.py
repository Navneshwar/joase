"""Runs the learner's SQL on small tables in memory, and shows a query one stage at a time."""
import re
import sqlite3

ROWS = 50
KEYWORDS = re.compile(r"(?i)\b(WITH|SELECT|FROM|WHERE|GROUP\s+BY|HAVING|WINDOW|ORDER\s+BY|LIMIT|UNION\s+ALL|UNION|INTERSECT|EXCEPT|"
                      r"(?:NATURAL\s+)?(?:(?:LEFT|RIGHT|FULL)(?:\s+OUTER)?\s+|INNER\s+|CROSS\s+)?JOIN)\b")
SKIP = re.compile(r"'(?:[^']|'')*'|\"[^\"]*\"|`[^`]*`|\[[^\]]*\]|--[^\n]*|/\*.*?\*/", re.S)


def quoted(name):
    return '"' + name.replace('"', '""') + '"'


def guard(action, *_):
    # Attached files are the only way out of a database that lives in memory.
    return sqlite3.SQLITE_DENY if action in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH) else sqlite3.SQLITE_OK


class Joined:
    """GROUP_CONCAT(x, separator ORDER BY key) for a SQLite before 3.44, as on the phone."""
    def __init__(self):
        self.rows, self.about = [], None

    def step(self, value, key, separator, distinct, down):
        self.about = separator, distinct, down
        if value is not None:
            self.rows.append((order([key]), value))

    def finalize(self):
        if not self.rows:
            return None
        separator, distinct, down = self.about
        values = [clean(v) for _, v in sorted(self.rows, key=lambda r: r[0], reverse=bool(down))]
        return str(separator).join(map(str, dict.fromkeys(values) if distinct else values))


def split(text, mark):
    """Cuts at a sign or word that stands outside of brackets, quotes and comments."""
    hidden = SKIP.sub(lambda m: "_" * len(m[0]), text)
    parts, start = [], 0
    for m in re.finditer(mark, hidden):
        if hidden[:m.start()].count("(") == hidden[:m.start()].count(")"):
            parts.append(text[start:m.start()])
            start = m.end()
    return [*parts, text[start:]]


def older(text):
    """Writes a sorted GROUP_CONCAT as a call of the class above. shortcut: one sort key, the only form interview answers use."""
    hidden = SKIP.sub(lambda m: "_" * len(m[0]), text)
    for m in reversed(list(re.finditer(r"(?i)\b(?:GROUP_CONCAT|STRING_AGG)\s*\(", hidden))):
        end = next((i for i in range(m.end(), len(hidden) + 1) if hidden[m.end():i].count(")") > hidden[m.end():i].count("(")), None)
        what = split(text[m.end():end - 1], r"(?i)\bORDER\s+BY\b") if end else []
        if len(what) != 2 or len(split(what[1], ",")) > 1:
            continue
        distinct = re.match(r"(?i)\s*DISTINCT\b", what[0])
        value, *separator = split(what[0][distinct.end():] if distinct else what[0], ",")
        key = re.sub(r"(?i)\s+(ASC|DESC)\s*$", "", what[1])
        down = bool(re.search(r"(?i)\sDESC\s*$", what[1]))
        text = f"{text[:m.start()]}joined({value}, {key}, {separator[0] if separator else chr(39) + ',' + chr(39)}, {int(bool(distinct))}, {int(down)}){text[end:]}"
    return text


class Older(sqlite3.Connection):
    def __init__(self, *given, **named):
        super().__init__(*given, **named)
        self.create_aggregate("joined", 5, Joined)

    def execute(self, text, *given):
        return super().execute(older(text), *given)


def load(tables, data):
    db = sqlite3.connect(":memory:", factory=sqlite3.Connection if sqlite3.sqlite_version_info >= (3, 44) else Older)
    db.set_authorizer(guard)  # first, because the text of a table can come from a copy that somebody else made
    for t in tables if data else []:
        columns = ", ".join(f"{quoted(name)} {kind}" for name, kind in t["columns"])
        db.execute(t.get("create") or f"CREATE TABLE {quoted(t['name'])} ({columns})")
        marks = ", ".join("?" * len(t["columns"]))
        names = ", ".join(quoted(name) for name, _ in t["columns"])
        db.executemany(f"INSERT INTO {quoted(t['name'])} ({names}) VALUES ({marks})", data[t["name"]])
    db.commit()
    return db


def statements(text):
    """Splits at semicolons outside of quotes and comments."""
    hidden = SKIP.sub(lambda m: " " * len(m[0]), text)
    ends = [i for i, c in enumerate(hidden) if c == ";"] + [len(text)]
    parts, start = [], 0
    for end in ends:
        if hidden[start:end].strip():
            parts.append(text[start:end].strip())
        start = end + 1
    return parts


def clean(value):
    if isinstance(value, bytes):
        return value.decode("utf8", "replace")
    if isinstance(value, float):
        if value in (float("inf"), float("-inf")):
            return "Infinity" if value > 0 else "-Infinity"
        value = round(value, 6)
        return int(value) if value.is_integer() else value
    return value


def query(tables, code, after=None):
    """The learner's SQL as a function from table rows to result rows."""
    parts = statements(code)

    def run(data):
        run.columns = []
        if not parts:
            raise ValueError("Write a query first.")
        db = load(tables, data)
        try:
            for part in parts:
                cursor = db.execute(part)
                rows = cursor.fetchall() if cursor.description else None
                run.columns = [c[0] for c in cursor.description or []]
            if after:
                rows = db.execute(after).fetchall()
            if rows is None:
                raise ValueError("The last statement gives no rows. End with a SELECT.")
            return [[clean(v) for v in row] for row in rows]
        finally:
            db.close()
    return run


def order(row):
    return [(type(v).__name__ if isinstance(v, str) or v is None else "number", v if v is not None else 0) for v in row]


def same(actual, expected, in_order):
    expected = [[clean(v) for v in row] for row in expected]
    return actual == expected if in_order else sorted(actual, key=order) == sorted(expected, key=order)


def clauses(text):
    """(keyword, start, end) for every keyword outside of brackets, quotes and comments."""
    hidden = SKIP.sub(lambda m: " " * len(m[0]), text)
    depth, flat = 0, []
    for c in hidden:
        depth -= c == ")"
        flat.append(c if depth == 0 else " " if c.isspace() else "_")
        depth += c == "("
    return [(re.sub(r"\s+", " ", m[1].upper()), m.start(), m.end()) for m in KEYWORDS.finditer("".join(flat))]


def named(text):
    """Splits `WITH a AS (...), b AS (...) SELECT` into the names, each part, and the main query."""
    found = clauses(text)
    if not found or found[0][0] != "WITH":
        return "", [], text
    main = next((start for word, start, _ in found[1:]), len(text))
    head = text[found[0][2]:main]
    recursive = re.match(r"(?i)\s*RECURSIVE\b", head)
    if recursive:
        head = head[recursive.end():]
    parts, depth, start = [], 0, 0
    hidden = SKIP.sub(lambda m: "_" * len(m[0]) if m[0][0] in "'\"`[" else " " * len(m[0]), head)
    for i, c in enumerate(hidden + ","):
        depth += (c == "(") - (c == ")")
        if c == "," and depth == 0:
            parts.append(head[start:i].strip())
            start = i + 1
    names = [re.match(r"[\"`\[]?(\w+)", re.sub(r"^(?:--[^\n]*\n\s*|/\*.*?\*/\s*)+", "", p, flags=re.S)) for p in parts]
    return "WITH RECURSIVE " if recursive else "WITH ", [(n[1], p) for n, p in zip(names, parts) if n], text[main:]


def plan(text):
    """(title, query) for each stage, in the order a database works them out."""
    opening, parts, main = named(text)
    stages = [(f"Build {name}", f"{opening}{', '.join(p for _, p in parts[:i + 1])}\nSELECT * FROM {name}") for i, (name, _) in enumerate(parts)]
    before = f"{opening}{', '.join(p for _, p in parts)}\n" if parts else ""
    found = clauses(main)
    joined = [i for i, (word, *_) in enumerate(found) if word.split()[0] in ("UNION", "INTERSECT", "EXCEPT")]
    if joined:
        edges = [0, *[found[i][1] for i in joined], next((s for w, s, _ in found[joined[-1]:] if w in ("ORDER BY", "LIMIT")), len(main))]
        for k in range(len(edges) - 1):
            piece = main[edges[k]:edges[k + 1]]
            word = found[joined[k - 1]][0] if k else ""
            stages.append((f"Part {k + 1}", before + piece[len(found[joined[k - 1]][0]):] if k else before + piece))
            if k:
                stages.append((word, before + main[:edges[k + 1]]))
    else:
        def piece(word):
            at = next((i for i, f in enumerate(found) if f[0] == word), None)
            if at is None:
                return ""
            stop = next((f[1] for f in found[at + 1:] if not f[0].endswith("JOIN")), len(main))
            return main[found[at][2]:stop].strip()
        source, where, group, having = map(piece, ("FROM", "WHERE", "GROUP BY", "HAVING"))
        if source:
            joins = [f for f in clauses(source) if f[0].endswith("JOIN")]
            stops = [f[1] for f in joins] + [len(source)]
            stages.append(("FROM: read the rows", f"{before}SELECT * FROM {source[:stops[0]]}"))
            for (word, *_), stop in zip(joins, stops[1:]):
                stages.append((f"{word}: match the rows", f"{before}SELECT * FROM {source[:stop]}"))
            base = source
            if where:
                base += f"\nWHERE {where}"
                stages.append(("WHERE: keep some rows", f"{before}SELECT * FROM {base}"))
            if group:
                keys = group if not re.fullmatch(r"[\d,\s]+", group) else ""
                pick = f"{keys}, COUNT(*)" if keys else "COUNT(*)"
                stages.append(("GROUP BY: one row per group", f"{before}SELECT {pick} AS rows_in_group FROM {base}\nGROUP BY {group}"))
                if having:
                    stages.append(("HAVING: keep some groups", f"{before}SELECT {pick} AS rows_in_group FROM {base}\nGROUP BY {group}\nHAVING {having}"))
            tail = next((f for f in found if f[0] in ("ORDER BY", "LIMIT")), None)
            if tail:
                stages.append(("SELECT: work out the columns", before + main[:tail[1]]))
    ends = [f for f in found if f[0] in ("ORDER BY", "LIMIT")]
    if len(ends) == 2:
        stages.append(("ORDER BY: put the rows in order", before + main[:ends[1][1]]))
    last = ends[-1][0] if ends else None
    return [*stages, ({"ORDER BY": "ORDER BY: put the rows in order", "LIMIT": "LIMIT: keep the first rows"}.get(last, "The result"), text)]


def stages(tables, code, data, after=None):
    """Every stage with its rows. A stage that cannot stand alone is left out."""
    parts = statements(code)
    if not parts:
        return dict(steps=[], stages=[], error="Write a query first.")
    db = load(tables, data)
    shown, error = [], None
    try:
        *early, last = parts
        for part in early:
            db.execute(part)
        changes = not re.match(r"(?i)\s*(?:--[^\n]*\n\s*|/\*.*?\*/\s*)*(SELECT|WITH|VALUES)\b", last, re.S) or (after and True)
        steps = ([("The table before", after)] if after else []) + [("Your statement", last)] if changes else plan(last)
        for i, (title, text) in enumerate(steps):
            try:
                cursor = db.execute(text)
                if after and i == len(steps) - 1:
                    cursor.fetchall()
                    cursor, title = db.execute(after), "The table afterwards"
                rows = [[clean(v) for v in row] for row in cursor.fetchmany(1000)]
            except sqlite3.Error as exc:
                if i == len(steps) - 1:
                    error = str(exc)
                continue
            columns = [c[0] for c in cursor.description or []]
            shown.append(dict(title=title, sql=text.strip(), columns=columns, rows=rows[:ROWS], total=len(rows)))
    except sqlite3.Error as exc:
        error = str(exc)
    finally:
        db.close()
    return dict(steps=[], stages=shown, error=error)
