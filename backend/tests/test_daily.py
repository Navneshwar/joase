"""Today, flashcards, solving time, notebook and restore."""
from datetime import date, timedelta
import json

from joase_api import cards, review
from test_journeys import BAD, PID, run, travel
from test_learning import client, loaded, solution  # noqa: F401


def steps(c, track="python"):
    return {s["id"]: s for s in c.get(f"/api/today?track={track}").json()["steps"]}


def configure(c, **more):
    r = c.put("/api/settings", json=dict(c.get("/api/settings").json(), **more))
    assert r.status_code == 200, r.text


def test_today_is_done_step_by_step(client, monkeypatch):  # noqa: F811
    configure(client, goal=1, focus="first-75")
    s = steps(client)
    assert "review" not in s and not s["new"]["done"] and not s["cards"]["done"]
    pid = s["new"]["place"]["problem"]
    assert "first-75" in client.app.state.catalog.problems[pid]["lists"]
    client.post(f"/api/problems/{pid}/hint", json=dict(step=1))
    assert run(client, solution(client, pid), pid=pid)["passed"]
    assert steps(client)["new"]["done"]
    for c in client.get("/api/cards").json()["cards"]:
        client.post(f"/api/cards/{c['id']}", json=dict(grade="good"))
    assert steps(client)["cards"]["done"]
    travel(monkeypatch, 1)
    s = steps(client)
    assert s["review"]["place"]["problem"] == pid and not s["cards"]["done"]
    run(client, solution(client, pid), pid=pid)
    s = steps(client)
    assert s["review"]["done"] and s["new"]["done"]


def test_every_day_has_a_plan_that_works(client, monkeypatch):  # noqa: F811
    seen = set()
    for n in range(16):
        travel(monkeypatch, n)
        for track in ("python", "sql"):
            for s in client.get(f"/api/today?track={track}").json()["steps"]:
                seen.add(s["id"])
                assert s["title"] and s["place"]["screen"]
                if s["place"].get("tool"):
                    assert client.get(f"/api/tools/{s['place']['tool']}").status_code == 200
    assert {"new", "cards", "game", "tool"} <= seen


def test_pace_until_the_interview(client):  # noqa: F811
    assert client.get("/api/today").json()["plan"] is None
    day = (date.today() + timedelta(30)).isoformat()
    configure(client, exam=day, focus="first-75", goal=2)
    plan = client.get("/api/today").json()["plan"]
    assert plan["left"] == plan["total"] == 75 and plan["days"] == 30 and plan["need"] == 4 and plan["finish"] > day
    assert client.put("/api/settings", json=dict(client.get("/api/settings").json(), exam="2027-02-31")).status_code == 422
    configure(client, exam=(date.today() - timedelta(3)).isoformat(), focus="gone")
    assert client.get("/api/today").json()["plan"]["days"] == -3


def test_cards_come_back_later_and_later(client, monkeypatch):  # noqa: F811
    first = client.get("/api/cards").json()["cards"]
    assert len(first) == cards.NEW and len({c["kind"] for c in first}) >= 3 and all(c["front"] and c["back"] for c in first)
    cid = first[0]["id"]
    grade = lambda g: client.post(f"/api/cards/{cid}", json=dict(grade=g)).json()
    assert grade("again")["due"] == review.today() and cid in {c["id"] for c in client.get("/api/cards").json()["cards"]}
    assert grade("good")["level"] == 0  # knowing it a minute after seeing the answer proves little
    levels, day = [], 0
    for _ in range(3):
        due = date.fromisoformat(grade("good")["due"]) if not levels else due
        with client.app.state.store.connect() as db:
            r = db.execute("SELECT level, due FROM cards WHERE id=?", (cid,)).fetchone()
        day = (date.fromisoformat(r["due"]) - date.today()).days
        travel(monkeypatch, day)
        got = grade("good")
        levels.append(got["level"])
        assert grade("good")["level"] == got["level"]
    assert levels == [1, 2, 3]
    assert client.post("/api/cards/nope", json=dict(grade="good")).status_code == 404
    assert all(c["place"].get("screen") for c in client.get("/api/cards?track=sql").json()["cards"])


def test_only_eight_new_cards_a_day(client):  # noqa: F811
    for _ in range(3):
        for c in client.get("/api/cards").json()["cards"]:
            client.post(f"/api/cards/{c['id']}", json=dict(grade="good"))
    with client.app.state.store.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM cards").fetchone()[0] == cards.NEW


def test_time_is_measured_until_the_first_solve(client):  # noqa: F811
    client.post(f"/api/problems/{PID}/time", json=dict(seconds=200))
    client.post(f"/api/problems/{PID}/run", json=dict(code=BAD, mode="submit", seconds=100))
    r = client.post(f"/api/problems/{PID}/run", json=dict(code=solution(client, PID), mode="submit", seconds=300)).json()
    assert r["seconds"] == 600
    client.post(f"/api/problems/{PID}/time", json=dict(seconds=900))
    assert client.post(f"/api/problems/{PID}/run", json=dict(code=solution(client, PID), mode="submit", seconds=50)).json()["seconds"] is None
    assert client.get("/api/report").json()["times"] == [dict(level="easy", minutes=10, aim=15, of=1)]
    assert client.post(f"/api/problems/{PID}/time", json=dict(seconds=-5)).status_code == 422


def test_notebook_holds_code_and_notes_safely(client):  # noqa: F811
    assert "fills itself" in client.get("/api/notebook").text
    run(client, solution(client, PID) + "# <script>alert(1)</script>")
    client.put(f"/api/problems/{PID}/remark", json=dict(text="ask <b>twice</b>"))
    page = client.get("/api/notebook").text
    assert "Two Price Tags" in page and "seen = {}" in page and "ask &lt;b&gt;twice" in page and "<script>" not in page and "1 question," in page


def test_a_saved_copy_brings_everything_back(client):  # noqa: F811
    own = client.post("/api/own", json=dict(title="Twice", statement="Double it.", code="def twice(n):", tests="twice(2) == 4")).json()["id"]
    run(client, solution(client, PID))
    run(client, "def twice(n): return 2 * n", pid=own)
    client.post("/api/notes", json=dict(text="class note"))
    configure(client, goal=7, focus="first-75")
    client.post(f"/api/cards/{client.get('/api/cards').json()['cards'][0]['id']}", json=dict(grade="good"))
    copy = client.get("/api/export").json()
    client.request("DELETE", "/api/data", json=dict(confirm=True))
    assert client.get(f"/api/problems/{own}").status_code == 404
    r = client.post("/api/restore", json=dict(confirm=True, data=copy))
    assert r.status_code == 200 and r.json()["solved"] == 2
    again = client.get("/api/export").json()
    assert {k: v for k, v in again.items()} == copy
    assert client.get(f"/api/problems/{own}").json()["solved"] and client.get("/api/settings").json()["goal"] == 7
    assert len(list(client.app.state.store.path.parent.glob("joase-*.sqlite3"))) == 1


def test_a_wrong_file_changes_nothing(client):  # noqa: F811
    run(client, solution(client, PID))
    copy = client.get("/api/export").json()
    broken = json.loads(json.dumps(copy))
    broken["attempts"][0]["id"] = "x"
    bad_own = dict(copy, custom=[dict(id="own-1", data="{}")])
    for data in ({}, dict(settings=[], attempts=[], progress=1), dict(copy, notes=["x"]), bad_own, dict(copy, custom=[dict(id="a")]), broken, dict(copy, progress=[dict(code="x")]), dict(copy, attempts=[dict(copy["attempts"][0], day="soon")]), dict(copy, interviews=[dict(at="2026-01-01", result=None, problems="{", minutes=5)]), dict(copy, activity=[dict(day="2026-13-01", runs=1)])):
        r = client.post("/api/restore", json=dict(confirm=True, data=data))
        assert r.status_code == 422 and r.json()["detail"], data.keys()
    assert client.post("/api/restore", json=dict(confirm=False, data=copy)).status_code == 400
    assert client.get("/api/export").json() == copy
    old = {k: [{a: b for a, b in r.items() if a not in ("counted", "old", "seconds", "redo")} for r in copy[k]] for k in ("settings", "attempts", "progress", "custom")}
    assert client.post("/api/restore", json=dict(confirm=True, data=old)).status_code == 200 and client.get("/api/state").json()["today"]["solved"] == 1


def test_more_after_the_solve(client):  # noqa: F811
    assert client.get(f"/api/problems/{PID}/more").status_code == 409
    run(client, solution(client, PID))
    more = client.get(f"/api/problems/{PID}/more").json()
    method = client.app.state.catalog.problems[PID]["method"]
    assert more["similar"] and more["similar"][0]["method"] == method and all(r["id"] != PID and not r["solved"] for r in more["similar"])
    # A few of the other ways, in the form the learner sees. tools/another.py checked all of them.
    another = client.app.state.catalog.another
    assert len(another) > 300 and set(another) <= set(client.app.state.catalog.problems)
    for pid in ("mixed-fridge-magnets", "cooling-machines", next(k for k in another if client.app.state.catalog.problems[k].get("tables"))):
        run(client, solution(client, pid), pid=pid)
        for way in client.get(f"/api/problems/{pid}/more").json()["ways"]:
            assert way["new"] or way["gone"]
            assert way["slow"] or run(client, way["code"], pid=pid)["passed"]


def test_topics_mix_and_levels_rise(client):  # noqa: F811
    met = []
    for _ in range(40):
        p = client.get("/api/state").json()["next"]["python"]
        assert p["id"] == steps(client)["new"]["place"]["problem"] if steps(client)["new"]["place"].get("problem") else True
        met.append((client.app.state.catalog.problems[p["id"]]["topic"], p["difficulty"]))
        with client.app.state.store.connect() as db:
            db.execute("INSERT INTO progress(problem,solved) VALUES(?,1) ON CONFLICT(problem) DO UPDATE SET solved=1", (p["id"],))
    topics = [t for t, _ in met]
    assert len(set(topics)) >= 5 and max(topics.count(t) for t in topics) <= 20
    assert [d for _, d in met[:3]] == ["easy"] * 3 and sum(d == "medium" for _, d in met) >= 12


def test_theory_joins_the_plan_when_it_is_used(client, monkeypatch):  # noqa: F811
    every = client.get("/api/theory").json()
    assert len(every) == 136 and len({t["id"] for t in every}) == 136 and all(t["q"].endswith(("?", ".")) and len(t["a"]) > 60 for t in every)
    assert "theory" not in steps(client)
    first = client.get("/api/cards?track=theory").json()["cards"]
    assert len(first) == cards.NEW and len({c["kind"] for c in first}) == 8
    for c in first:
        client.post(f"/api/cards/{c['id']}", json=dict(grade="good"))
    s = steps(client)
    assert s["theory"]["done"] and not s["cards"]["done"]  # each deck has its own new cards
    travel(monkeypatch, 1)
    assert not steps(client)["theory"]["done"] and sum(t["level"] == 1 for t in client.get("/api/theory").json()) == cards.NEW
    assert client.get("/api/help/find", params=dict(q="what is a deadlock")).json()[0]["theory"]


def test_report_compares_two_weeks(client, monkeypatch):  # noqa: F811
    run(client, solution(client, PID))
    travel(monkeypatch, 8)
    run(client, solution(client, "mixed-fridge-magnets"), pid="mixed-fridge-magnets")
    assert client.get("/api/report").json()["week"] == [dict(solved=1, days=1), dict(solved=1, days=1)]


def test_an_old_study_list_becomes_the_new_one_of_the_same_size(client):
    for old, new in (("grind-75", "first-75"), ("top-150", "core-150"), ("top-sql-50", "sql-50"), ("core-150", "core-150"), ("", "")):
        configure(client, focus=old)
        assert client.get("/api/settings").json()["focus"] == new
