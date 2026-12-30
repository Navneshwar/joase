"""Whole journeys, across features. Most of these went wrong before the review of 2026-12-26."""
from collections import Counter
from datetime import date, datetime, timedelta
import json
import sqlite3

import pytest

from joase_api import custom, interview, memory, review, runner, tools
from joase_api.db import Store
from test_learning import client, loaded, solution  # noqa: F401

PID = "two-price-tags"
BAD = "def two_price_tags(p, g): return 7"


def run(c, code, mode="submit", pid=PID):
    return c.post(f"/api/problems/{pid}/run", json=dict(code=code, mode=mode)).json()


def travel(monkeypatch, days):
    day = (date.today() + timedelta(days)).isoformat()
    monkeypatch.setattr(review, "today", lambda: day)


def test_papers_hold_every_question(client):  # noqa: F811
    c = client.app.state.catalog
    for track, sql in (("python", False), ("sql", True)):
        every = [p for p in c.problems.values() if p.get("asked") and bool(p.get("tables")) == sql]
        kept = client.app.state.catalog.papers.get(track, [])
        papers = interview.papers(every, kept)
        # A test keeps its number for ever. tools/release.py writes new ones into content/papers.json.
        assert papers[:len(kept)] == kept
        assert {i for paper in papers for i in paper} == {p["id"] for p in every}
        assert all([c.problems[i]["difficulty"] for i in paper] == ["easy", "medium", "hard"] for paper in papers)
        assert len({tuple(p) for p in papers}) == len(papers) == client.get(f"/api/tests?track={track}").json()["total"]


def test_a_test_paper_from_start_to_score(client):  # noqa: F811
    t = client.post("/api/interviews", json=dict(track="python", test=5, minutes=75)).json()
    assert t["test"] == 5 and [p["difficulty"] for p in t["problems"]] == ["easy", "medium", "hard"]
    first = t["problems"][0]["id"]
    run(client, solution(client, first), pid=first)
    client.put(f"/api/problems/{first}/draft?interview={t['id']}", json=dict(code="mine"))
    done = client.post(f"/api/interviews/{t['id']}/finish").json()
    assert done["solved"] == 1 and done["problems"][0]["code"] == "mine"
    assert client.get("/api/tests").json()["best"] == {"5": 1} and client.get("/api/tests?track=sql").json()["best"] == {}
    assert client.post("/api/interviews", json=dict(test=9999)).status_code == 404


def test_no_help_and_no_old_code_in_an_interview(client):  # noqa: F811
    paper = next(n for n, p in enumerate(interview.papers([p for p in client.app.state.catalog.problems.values() if p.get("asked") and not p.get("tables")], client.app.state.catalog.papers.get("python", [])), 1) if PID in p)
    run(client, solution(client, PID))
    client.put(f"/api/problems/{PID}/draft", json=dict(code="old answer"))
    client.put(f"/api/problems/{PID}/remark", json=dict(text="use a dict"))
    t = client.post("/api/interviews", json=dict(test=paper)).json()
    inside = client.get(f"/api/problems/{PID}?interview={t['id']}").json()
    assert "pass" in inside["code"] and inside["solution"] is None and inside["remark"] == "" and inside["interview"]["id"] == t["id"]
    # The same question opened from anywhere else gives nothing away either.
    assert client.get(f"/api/problems/{PID}").json()["interview"]["id"] == t["id"]
    for path, body in ((f"/problems/{PID}/hint", dict(step=4)), (f"/problems/{PID}/watch", {}), (f"/problems/{PID}/race", dict(code="x")), (f"/training/{PID}/give-up", dict(game="build")), ("/chat", dict(problem_id=PID, message="help"))):
        assert client.post("/api" + path, json=body).status_code == 409, path
    assert client.get(f"/api/problems/{PID}/history").status_code == client.get(f"/api/training/build?problem_id={PID}").status_code == 409
    client.put(f"/api/problems/{PID}/draft?interview={t['id']}", json=dict(code="new try"))
    assert client.get(f"/api/problems/{PID}?interview={t['id']}").json()["code"] == "new try"
    client.post(f"/api/interviews/{t['id']}/finish")
    after = client.get(f"/api/problems/{PID}").json()
    assert after["code"] == "old answer" and after["remark"] == "use a dict" and after["interview"] is None


def test_opened_solution_comes_back_tomorrow_with_an_empty_editor(client, monkeypatch):  # noqa: F811
    for step in (1, 2, 3, 4):
        client.post(f"/api/problems/{PID}/hint", json=dict(step=step))
    run(client, solution(client, PID))
    client.put(f"/api/problems/{PID}/draft", json=dict(code=solution(client, PID)))
    state = client.get("/api/state").json()
    assert not state["due"] and state["today"]["solved"] == 0 and state["next"]["python"]["id"] != PID
    travel(monkeypatch, 1)
    assert [p["id"] for p in client.get("/api/state").json()["due"]] == [PID]
    again = client.get(f"/api/problems/{PID}?review=1").json()
    assert again["again"] and "pass" in again["code"] and again["hints"] == [] and not again["solution_open"] and again["solution"] is None
    client.put(f"/api/problems/{PID}/draft?review=1", json=dict(code="half"))
    assert client.get(f"/api/problems/{PID}?review=1").json()["code"] == "half"
    r = run(client, solution(client, PID))
    assert r["passed"] and r["move"] == "cheer" and client.get(f"/api/problems/{PID}").json()["solved"]
    assert client.get("/api/state").json()["today"]["solved"] == 1


def test_a_peek_during_a_review_is_no_proof(client, monkeypatch):  # noqa: F811
    client.post(f"/api/problems/{PID}/hint", json=dict(step=1))
    run(client, solution(client, PID))
    travel(monkeypatch, 1)
    for step in (1, 2, 3, 4):
        client.post(f"/api/problems/{PID}/hint", json=dict(step=step))
    assert run(client, solution(client, PID))["move"] == "combo"
    travel(monkeypatch, 2)
    assert client.get(f"/api/problems/{PID}").json()["status"] == "due"


def test_goal_and_streak_count_work_once(client, monkeypatch):  # noqa: F811
    run(client, solution(client, PID), "run")
    assert client.get("/api/progress").json()["streak"] == 1
    run(client, solution(client, PID))
    assert client.get("/api/state").json()["today"]["solved"] == 1
    travel(monkeypatch, 1)
    run(client, solution(client, PID))
    assert client.get("/api/state").json()["today"] == dict(solved=0, streak=2)


def test_half_written_code_is_begun(client):  # noqa: F811
    client.get(f"/api/problems/{PID}")
    assert client.get(f"/api/problems/{PID}").json()["status"] == "new"
    client.put(f"/api/problems/{PID}/draft", json=dict(code="class Solution:\n    x = 1"))
    assert client.get(f"/api/problems/{PID}").json()["status"] == "tried" and client.get("/api/state").json()["next"]["python"]["id"] == PID


def test_changed_own_question_starts_a_new_history(client):  # noqa: F811
    body = dict(title="Twice", statement="Double it.", code="def twice(n):", tests="twice(2) == 4\ntwice(3) == 6")
    pid = client.post("/api/own", json=body).json()["id"]
    run(client, "def twice(n): return n", pid=pid)
    client.put(f"/api/own/{pid}", json=dict(body, tests="twice(2) == 5\ntwice(3) == 7"))
    assert client.get(f"/api/problems/{pid}/history").json() == []
    run(client, "def twice(n): return 2 * n + 1", pid=pid)
    assert not any(a["later_passed"] for m in client.get("/api/journal").json()["mistakes"] for a in m["attempts"])


def test_a_mistake_counts_on_every_question(tmp_path):
    problems = {str(i): dict(mistakes=["wrong_loop"]) for i in range(6)} | dict(other=dict(mistakes=[]))
    with Store(tmp_path).connect() as db:
        def add(pid, label, good):
            db.execute("INSERT INTO attempts(problem,topic,title,at,day,code,diff,mode,passed,help,label,ms,qualified) VALUES(?,'','','','2026-01-01','','','submit',?,0,?,1,?)", (pid, good, label, good))
        add("5", "wrong_loop", 0)
        for i in range(4):
            add(str(i), None, 1)
        add("other", "wrong_loop", 0)
        add("4", None, 1)
        assert memory.beaten(db, type("C", (), dict(problems=problems)), "4") == []


def test_one_round_gives_one_result(client):  # noqa: F811
    name = client.get(f"/api/training/bug?problem_id={PID}").json()["name"]
    client.post(f"/api/training/bug/{PID}/break", json=dict(name=name, input="[3, 3], 6"))
    client.post(f"/api/training/{PID}/give-up", json=dict(game="bug", name=name, broken=True))
    assert client.get("/api/training").json()["bug"] == dict(played=1, won=1)


def test_the_cost_game_opens_the_solution(client):  # noqa: F811
    q = client.get("/api/training/cost").json()["problem"]
    client.post(f"/api/training/cost/{q}", json=dict(picked="O(n)"))
    run(client, solution(client, q), pid=q)
    assert not client.get(f"/api/problems/{q}").json()["solved"]


def test_delete_everything_takes_the_safety_copies_too(client):  # noqa: F811
    copy = client.app.state.store.path.with_name("joase-2026-01-01.sqlite3")
    copy.write_bytes(b"x")
    client.request("DELETE", "/api/data", json=dict(confirm=True))
    assert not copy.exists() and client.app.state.store.path.exists()


def test_upgrade_keeps_what_was_solved(tmp_path):
    store = Store(tmp_path)
    with store.connect() as db:
        db.execute("INSERT INTO attempts(problem,topic,title,at,day,code,diff,mode,passed,help,ms,qualified) VALUES('a','','','','2026-01-01','','','submit',1,0,1,1)")
        for sql in ("ALTER TABLE attempts DROP COLUMN counted", "ALTER TABLE attempts DROP COLUMN old", "ALTER TABLE progress DROP COLUMN redo", "ALTER TABLE interviews DROP COLUMN drafts", "DROP TABLE training", "PRAGMA user_version=3"):
            db.execute(sql)
    with Store(tmp_path).connect() as db:
        assert db.execute("SELECT counted, old FROM attempts").fetchone()[:] == (1, 0) and db.execute("SELECT COUNT(*) FROM training").fetchone()[0] == 0
    assert len(list(tmp_path.glob("joase-*.sqlite3"))) == 1


# Pro tools

def test_every_tool_lesson_is_true(client):  # noqa: F811
    every = client.app.state.tools
    assert set(every) == set(tools.LOOKS) and len(every) >= 30
    for t in every.values():
        inputs = [tools.ROWS, tools.FEW] if t["track"] == "sql" else t["cases"]
        if t["track"] == "sql":
            for data in inputs:
                a, b = (tools.result(t, t[k], data) for k in ("before", "after"))
                assert not a[1] and not b[1] and sorted(map(repr, a[0])) == sorted(map(repr, b[0])) and b[0], (t["id"], a, b)
            continue
        tests = []
        for args in inputs:
            value, failed, _ = tools.result(t, t["before"], args)
            assert not failed, (t["id"], failed)
            tests.append(dict(args=args, expected=value))
        r = runner.execute(t["after"], t["function"], tests)
        assert r["passed"], (t["id"], r["failure"])
        assert not tools.lacking(t, t["after"]) and tools.lacking(t, t["before"]), t["id"]


def test_tool_page_and_exercise(client):  # noqa: F811
    page = client.get("/api/tools/lambda").json()
    assert page["problems"] and "lambda" in page["after"] and not page["done"]
    check = lambda tid, code: client.post(f"/api/tools/{tid}/check", json=dict(code=code)).json()
    assert "not in it yet" in check("lambda", page["before"])["text"] and not check("lambda", "def by_age(p): return 1")["ok"] and "error" in check("lambda", "def by_age(")["text"]
    assert check("lambda", page["after"])["ok"] and client.get("/api/tools/lambda").json()["done"]
    sql = client.get("/api/tools/sql-case").json()
    assert check("sql-case", sql["after"])["ok"] and not check("sql-case", "SELECT 1")["ok"]
    assert client.post("/api/trace", json=page["demo"]).json()["steps"] and client.post("/api/trace", json=sql["demo"]).json()["stages"]
    empty = [t["id"] for t in client.get("/api/tools").json() if not client.get(f"/api/tools/{t['id']}").json()["problems"]]
    assert set(empty) <= {"groupby", "walrus"}, empty


@pytest.mark.parametrize("code, tool", [
    ("def f(a):\n    out = []\n    for x in a:\n        out.append(x + 1)\n    return out", "list-comprehension"),
    ("def f(a):\n    for i in range(len(a)):\n        print(i, a[i])", "enumerate"),
    ("def f(a, b):\n    for i in range(len(a)):\n        print(a[i], b[i])", "zip"),
    ("def f(a):\n    c = {}\n    for x in a:\n        if x in c:\n            c[x] += 1\n        else:\n            c[x] = 1\n    return c", "counter"),
    ("def f(a):\n    c = {}\n    for x in a:\n        c[x] = c.get(x, 0) + 1\n    return c", "counter"),
    ("def f(a):\n    g = {}\n    for x in a:\n        if x[0] not in g:\n            g[x[0]] = []\n        g[x[0]].append(x)", "defaultdict"),
    ("def f(a):\n    for x in a:\n        if x < 0:\n            return True\n    return False", "any-all"),
    ("def f(a):\n    s = 0\n    for x in a:\n        s += x\n    return s", "sum-generator"),
    ("def f(a, b):\n    t = a\n    a = b\n    b = t\n    return a, b", "unpacking"),
    ("def f(q):\n    while q:\n        print(q.pop(0))", "deque"),
])
def test_advice_names_the_right_tool(code, tool):
    assert [x["tool"] for x in tools.advice(code)] == [tool]


def test_advice_stays_quiet_on_good_code(client):  # noqa: F811
    assert tools.advice("def f(a):\n    for i in range(len(a)):\n        a[i] = a[i] + 1\n    return a") == [] and tools.advice("def f(") == []
    assert tools.advice("def f(a):\n    out = []\n    for x in a:\n        if x not in out:\n            out.append(x)\n    return out") == []
    assert tools.advice("def f(a, b):\n    n = 0\n    for x in a:\n        if n < len(b):\n            n += 1\n    return n") == []
    # Two running values need a loop, so there is nothing to say.
    assert tools.advice("def f(a):\n    s = 0\n    for x in a:\n        s += x\n        print(s)") == []


# The report

def test_report_grows_with_the_learner(client):  # noqa: F811
    r = client.get("/api/report").json()
    assert r["level"] == 1 and r["next"]["name"] == "Beginner" and not r["sure"] and [s["title"] for s in r["steps"]] == ["Collect ten easy ones"]
    for _ in range(2):
        run(client, BAD)
    easy = [p for p in client.app.state.catalog.problems.values() if p["difficulty"] == "easy" and not p.get("tables") and p.get("asked")]
    seen = Counter()
    chosen = [p for p in easy if not seen.update([p["topic"]]) and seen[p["topic"]] <= 2]
    # Two each from six topics, whatever the order of the questions is.
    chosen = sorted((p for p in chosen if seen[p["topic"]] >= 2), key=lambda p: p["topic"])[:12]
    now = datetime.now().astimezone().isoformat()
    with client.app.state.store.connect() as db:
        for p in chosen:
            db.execute("INSERT OR REPLACE INTO progress(problem,solved) VALUES(?,1)", (p["id"],))
            db.execute("INSERT INTO attempts(problem,topic,title,at,day,code,diff,mode,passed,help,ms,qualified) VALUES(?,?,?,?,?,?,'','submit',1,0,1,1)", (p["id"], p["topic"], p["title"], now, review.today(), "def f(a):\n    out = []\n    for x in a:\n        out.append(x)\n    return out"))
    r = client.get("/api/report").json()
    titles = [s["title"] for s in r["steps"]]
    assert r["level"] == 2 and r["next"]["name"] == "Builder" and "Work under time" in titles and any("pro tool" in t for t in titles) and len(titles) <= 5
    assert all(s["place"]["screen"] for s in r["steps"]) and {x["id"]: x["of"] for x in r["skills"]}["first"] >= 10


def test_usual_mistakes_fit_the_language(client):  # noqa: F811
    run(client, "SELECT nothing", pid="not-invited-by-two")
    run(client, "x = (", pid=PID)
    assert client.get("/api/problems/counting-rooms").json()["checklist"] == ["Python slip"]
    assert client.get("/api/problems/longest-hikers").json()["checklist"] == ["SQL slip"]


def test_equally_good_rewrites_are_accepted(client):  # noqa: F811
    check = lambda tid, code: client.post(f"/api/tools/{tid}/check", json=dict(code=code)).json()["ok"]
    assert check("sets", "def shared(a, b):\n    return sorted(set(a).intersection(b))")
    assert check("cache", "def ways(n):\n    @lru_cache(None)\n    def climb(k):\n        return 1 if k < 2 else climb(k - 1) + climb(k - 2)\n    return climb(n)")
    assert check("sort-key", "def ranking(players):\n    players.sort(key=lambda p: (-p[1], p[0]))\n    return players")


def test_wrong_code_cannot_win_a_race(client):  # noqa: F811
    run(client, solution(client, PID))
    assert client.post(f"/api/problems/{PID}/race", json=dict(code="def two_price_tags(p, g): return None")).status_code == 422


def test_help_after_the_solve_changes_no_number(client):  # noqa: F811
    run(client, solution(client, PID))
    for step in (1, 2, 3, 4):
        client.post(f"/api/problems/{PID}/hint", json=dict(step=step))
    assert next(s for s in client.get("/api/report").json()["skills"] if s["id"] == "alone")["value"] == 100


def test_time_that_ran_out_elsewhere(client):  # noqa: F811
    t = client.post("/api/interviews", json=dict(test=1, minutes=5)).json()
    pid = t["problems"][0]["id"]
    client.put(f"/api/problems/{pid}/draft?interview={t['id']}", json=dict(code="almost"))
    with client.app.state.store.connect() as db:
        db.execute("UPDATE interviews SET at=?", ((datetime.now().astimezone() - timedelta(hours=1)).isoformat(),))
    assert client.get(f"/api/problems/{pid}").json()["code"] == "almost"
    client.put(f"/api/problems/{pid}/draft?interview={t['id']}", json=dict(code="almost done"))
    assert client.get(f"/api/problems/{pid}").json()["code"] == "almost done"
    # Taking the same paper again hides what was written the first time.
    assert client.get("/api/interviews").json()[0]["problems"][0]["code"] == "almost done"
    client.post("/api/interviews", json=dict(test=1))
    assert client.get("/api/interviews").json()[1]["problems"][0]["code"] is None


def test_examples_alone_count_as_presence(client, monkeypatch):  # noqa: F811
    run(client, BAD)
    travel(monkeypatch, 5)
    assert "ghosting" in {b["id"] for b in client.get("/api/roast").json()["burns"]}
    run(client, solution(client, PID), "run")
    assert "ghosting" not in {b["id"] for b in client.get("/api/roast").json()["burns"]}


def test_words_that_only_sound_serious():
    from joase_api import friend
    assert not friend.DANGER.search("I should cut myself some slack") and not friend.DANGER.search("killing myself laughing") and friend.DANGER.search("I want to kill myself")
