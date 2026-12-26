from joase_api import runner, sql

TABLES = [dict(name="Staff", columns=[["id", "INT"], ["name", "TEXT"], ["team", "INT"], ["pay", "INT"]]),
          dict(name="Team", columns=[["id", "INT"], ["title", "TEXT"]])]
DATA = dict(Staff=[[1, "Ann", 1, 50], [2, "Bo", 1, 70], [3, "Cy", 2, 40], [4, "Di", None, 90]], Team=[[1, "Red"], [2, "Blue"]])


def run(code, expected, compare="rows", after=None):
    tests = [dict(args=[DATA], expected=expected, visible=True)]
    return runner.execute(code, "query", tests, compare, tables=TABLES, after=after)


def test_rows_match_in_any_order_unless_asked():
    assert run("SELECT name FROM Staff WHERE pay > 45", [["Di"], ["Ann"], ["Bo"]])["passed"]
    assert not run("SELECT name FROM Staff WHERE pay > 45", [["Di"], ["Ann"], ["Bo"]], "rows_in_order")["passed"]
    assert run("SELECT AVG(pay) FROM Staff WHERE team = 1", [[60]])["passed"]
    assert not run("SELECT team FROM Staff", [[1], [2], [None]])["passed"]


def test_changes_are_checked_through_the_table():
    assert run("DELETE FROM Staff WHERE team IS NULL;", [[1], [2], [3]], after="SELECT id FROM Staff")["passed"]


def test_mistakes_give_plain_errors():
    assert "syntax error" in run("SELEC 1", [])["failure"]["error"]
    assert run("", [])["failure"]["error"] == "ValueError: Write a query first."
    assert run("DELETE FROM Staff", [])["failure"]["kind"] == "error"
    assert "not authorized" in run("ATTACH 'x.db' AS x; SELECT 1", [])["failure"]["error"]
    endless = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT COUNT(*) FROM n"
    assert run(endless, [])["failure"]["kind"] in ("timeout", "memory")


def titles(code):
    shown = sql.stages(TABLES, code, DATA)
    assert shown["error"] is None
    return [(s["title"].split(":")[0], s["total"]) for s in shown["stages"]]


def test_stages_follow_the_order_of_work():
    code = """SELECT t.title, COUNT(*) AS n -- FROM here is a comment
              FROM Staff s LEFT JOIN Team t ON t.id = s.team
              WHERE s.pay > (SELECT MIN(pay) FROM Staff) GROUP BY t.title HAVING COUNT(*) > 1 ORDER BY n LIMIT 3;"""
    assert titles(code) == [("FROM", 4), ("LEFT JOIN", 4), ("WHERE", 3), ("GROUP BY", 2), ("HAVING", 1), ("SELECT", 1), ("ORDER BY", 1), ("LIMIT", 1)]


def test_stages_show_named_parts_and_unions():
    code = "WITH a AS (SELECT * FROM Staff WHERE pay > 45), b(x) AS (SELECT COUNT(*) FROM a) SELECT x FROM b"
    assert titles(code) == [("Build a", 3), ("Build b", 1), ("FROM", 1), ("The result", 1)]
    code = "SELECT name FROM Staff UNION ALL SELECT title FROM Team ORDER BY 1"
    assert titles(code) == [("Part 1", 4), ("Part 2", 2), ("UNION ALL", 6), ("ORDER BY", 6)]
    code = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 3) SELECT i FROM n"
    assert titles(code)[0] == ("Build n", 3)


def test_replay_reports_errors_and_window_functions():
    assert sql.stages(TABLES, "SELECT nope FROM Staff", DATA)["error"] == "no such column: nope"
    shown = runner.replay("SELECT name, RANK() OVER (PARTITION BY team ORDER BY pay DESC) FROM Staff", "query", [DATA], tables=TABLES)
    assert [s["total"] for s in shown["stages"]] == [4, 4]


def test_queries_cannot_reach_files(tmp_path):
    target = (tmp_path/"out.db").as_posix()
    for code in (f"VACUUM INTO '{target}'", f"ATTACH '{target}' AS z; CREATE TABLE z.t(x)", "SELECT load_extension('x')"):
        assert run(code, [])["failure"]["kind"] == "error"
    assert not (tmp_path/"out.db").exists()
    assert sql.stages(TABLES, "-- nothing yet", DATA)["error"] == "Write a query first."


def test_a_sorted_group_concat_also_works_on_the_older_sqlite_of_the_phone():
    import sqlite3
    old, new = sqlite3.connect(":memory:", factory=sql.Older), sqlite3.connect(":memory:")
    for db in (old, new):
        db.execute("CREATE TABLE t(g INT, x TEXT, n INT)")
        db.executemany("INSERT INTO t VALUES(?,?,?)", [(1, "b", 2), (1, "a", 10), (1, "b", 2), (1, None, 1), (2, None, 3), (2, "ORDER BY", 1), (3, None, 1)])
    for text in ["SELECT g, GROUP_CONCAT(DISTINCT x ORDER BY x) FROM t GROUP BY g ORDER BY g", "SELECT g, group_concat(x, ' (;) ' ORDER BY n DESC) AS a FROM t GROUP BY g",
                 "SELECT string_agg(upper(x), '-' ORDER BY abs(n)) FROM t", "SELECT GROUP_CONCAT(x) || GROUP_CONCAT(n ORDER BY n), 'GROUP_CONCAT(x ORDER BY x)' FROM t WHERE g = 1"]:
        assert old.execute(text).fetchall() == new.execute(text).fetchall(), text


def test_a_wrong_query_still_gives_a_whole_replay():
    """The page reads the length of steps. Without that field a mistake in the SQL left a blank window."""
    for code in ("", "SELECT", "SELECT * FROM nowhere", "SELECT 9e999"):
        shown = runner.replay(code, "", [{}], None, [dict(name="", columns=[])])
        assert shown["steps"] == [] and isinstance(shown["stages"], list) and (shown["error"] or shown["stages"][0]["rows"] == [["Infinity"]])
