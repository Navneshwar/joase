"""The learning center, question list, quiz, interviews, notes and own SQL problems, on the real content."""
import copy
from datetime import datetime, timedelta
import json
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from joase_api import ai, custom, main, notes
from joase_api.content import Catalog
from joase_api.main import create_app

CONTENT = Path(__file__).resolve().parents[2]/"content"


@pytest.fixture(scope="module")
def loaded():
    return Catalog(CONTENT)


@pytest.fixture
def client(tmp_path, monkeypatch, loaded):
    def catalog(_):
        fresh = copy.copy(loaded)
        fresh.problems = dict(loaded.problems)
        return fresh
    monkeypatch.setattr(main, "Catalog", catalog)
    with TestClient(create_app(tmp_path, CONTENT, "t"), base_url="http://127.0.0.1", headers={"X-Joase-Token": "t"}) as c:
        yield c


def solution(client, pid):
    return next(p for p in [client.app.state.catalog.problems[pid]])["solution"]


def test_every_problem_has_a_method_page_and_every_page_has_problems(client):
    every = client.get("/api/problems").json()
    pages = {m["id"]: m for t in client.get("/api/library").json() for m in t["methods"]}
    assert {p["method"] for p in every} == set(pages)
    assert all(m["total"] for m in pages.values())
    m = client.get("/api/methods/kadane").json()
    assert m["topic"] == "arrays" and m["problems"] and m["demo"]["code"]
    assert client.get("/api/methods/nope").status_code == 404


def test_questions_have_our_own_titles_and_no_foreign_links(client):
    every = {p["id"]: p for p in client.get("/api/problems").json()}
    assert every["two-price-tags"]["title"] == "Two Price Tags" and every["counting-rooms"]["title"] == "Rooms on the Floor Plan"
    assert len({p["title"].lower() for p in every.values()}) == len(every)
    links = {i: p.get("link") for i, p in client.app.state.catalog.problems.items()}
    # Only an adapted text names its source, because its licence asks for that.
    assert all(x is None or x["title"].startswith("From CSES") and x["url"].startswith("https://cses.fi/") for x in links.values())
    assert sum(x is not None for x in links.values()) == 68
    asked = [p for p in every.values() if p["asked"]]
    assert all(links[p["id"]] for p in every.values() if not p["asked"])
    assert len(asked) >= 436 and sum(p["lang"] == "sql" for p in asked) >= 100


def test_watch_needs_the_third_hint_and_hides_the_code(client):
    watch = "/api/problems/two-price-tags/watch"
    assert client.post(watch, json={}).status_code == 409
    for _ in range(3):
        client.post("/api/problems/two-price-tags/hint")
    shown = client.post(watch, json={}).json()
    assert shown["steps"] and shown["code"] is None
    client.post("/api/problems/two-price-tags/hint")
    assert client.post(watch, json={}).json()["code"]
    pid = "cold-washable-labels"
    for _ in range(3):
        client.post(f"/api/problems/{pid}/hint")
    assert all(s["sql"] == "" for s in client.post(f"/api/problems/{pid}/watch", json={}).json()["stages"])


def test_own_input_is_compared_with_the_right_answer(client):
    r = client.post("/api/problems/two-price-tags/try", json=dict(code="def two_price_tags(prices, gift): return [0, 0]", input="prices = [3, 4], gift = 7")).json()
    assert r["actual"] == [0, 0] and r["expected"] == [0, 1] and r["known"]
    bad = client.post("/api/problems/two-price-tags/try", json=dict(code="x", input="prices = oops("))
    assert bad.status_code == 422 and "prices = ..." in bad.json()["detail"]


def test_sql_problem_runs_replays_and_gets_a_label(client):
    pid = "not-invited-by-two"
    wrong = "SELECT name FROM Guest WHERE invited_by <> 2"
    r = client.post(f"/api/problems/{pid}/run", json=dict(code=wrong, mode="submit")).json()
    assert not r["passed"] and r["label"]["type"] == "missed_null" and r["failure"]["columns"] == ["name"]
    r = client.post(f"/api/problems/{pid}/run", json=dict(code="SELEC", mode="run")).json()
    assert r["label"]["type"] == "sql_slip"
    assert client.post(f"/api/problems/{pid}/trace", json=dict(code=wrong)).json()["stages"]
    assert client.post(f"/api/problems/{pid}/run", json=dict(code=solution(client, pid), mode="submit")).json()["passed"]
    p = client.get(f"/api/problems/{pid}").json()
    assert p["solution"] and p["lang"] == "sql" and p["tables"][0]["name"] == "Guest"
    assert [h["passed"] for h in client.get(f"/api/problems/{pid}/history").json()] == [True, False]


def test_quiz_offers_the_right_method_once(client):
    q = client.get("/api/quiz?track=sql").json()
    ids = [o["id"] for o in q["options"]]
    assert len(set(ids)) == 4 and "title" not in q
    right = client.get(f"/api/problems/{q['problem']}").json()["method"]
    assert right in ids
    assert client.post("/api/quiz", json=dict(problem=q["problem"], picked=right)).json()["right"]
    assert not client.post("/api/quiz", json=dict(problem=q["problem"], picked=next(i for i in ids if i != right))).json()["right"]
    assert client.get("/api/progress").json()["quiz"] == dict(asked=2, right=1)


def test_interview_counts_only_its_own_time_and_hides_topics(client):
    i = client.post("/api/interviews", json=dict(track="python", level="easy", count=2, minutes=30)).json()
    assert len(i["problems"]) == 2 and all(p["topic"] is None and p["method"] is None for p in i["problems"])
    assert client.post("/api/interviews", json={}).status_code == 409
    pid = i["problems"][0]["id"]
    client.post(f"/api/problems/{pid}/run", json=dict(code="x = 1", mode="submit"))
    client.post(f"/api/problems/{pid}/run", json=dict(code=solution(client, pid), mode="submit"))
    done = client.post(f"/api/interviews/{i['id']}/finish").json()
    assert done["finished"] and done["solved"] == 1
    first = next(p for p in done["problems"] if p["id"] == pid)
    assert first["tries"] == 2 and first["minute"] == 1 and first["topic"]
    # One that ran out while the app was closed ends by itself.
    j = client.post("/api/interviews", json=dict(track="sql", count=1)).json()
    with client.app.state.store.connect() as db:
        db.execute("UPDATE interviews SET at=? WHERE id=?", ((datetime.now().astimezone() - timedelta(hours=3)).isoformat(), j["id"]))
    assert client.get("/api/interviews").json()[0]["finished"]


def test_next_question_is_new_until_one_was_begun(client):
    first = client.get("/api/state").json()["next"]
    assert first["python"]["difficulty"] == "easy" and not first["python"]["begun"] and first["sql"]["lang"] == "sql"
    client.post("/api/problems/two-price-tags/run", json=dict(code="x = 1", mode="submit"))
    now = client.get("/api/state").json()["next"]
    assert now["python"]["id"] == "two-price-tags" and now["python"]["begun"] and now["sql"] == first["sql"]


def test_progress_streak_and_remarks(client):
    client.post("/api/problems/two-price-tags/run", json=dict(code=solution(client, "two-price-tags"), mode="submit"))
    p = client.get("/api/progress").json()
    assert client.get("/api/state").json()["today"] == dict(solved=1, streak=1)
    assert p["streak"] == 1 and p["today"]["solved"] == 1 and sum(x["solved"] for x in p["levels"]) == 1
    client.put("/api/problems/two-price-tags/remark", json=dict(text="use a dict"))
    assert client.get("/api/problems/two-price-tags").json()["remark"] == "use a dict"


SQL = dict(kind="sql", title="Big spenders", statement="Who paid more than 5?", tables="CREATE TABLE Meal (name TEXT, price INT); INSERT INTO Meal VALUES ('Ann', 9), ('Bo', 3), ('Cy', 7);",
           answer="SELECT name FROM Meal WHERE price > 5", any_order=True)


def test_own_sql_problem_can_be_made_changed_and_solved(client):
    pid = client.post("/api/own", json=SQL).json()["id"]
    run = lambda code: client.post(f"/api/problems/{pid}/run", json=dict(code=code, mode="submit")).json()["passed"]
    assert run("SELECT name FROM Meal WHERE price >= 6") and not run("SELECT name FROM Meal")
    form = client.get(f"/api/own/{pid}").json()
    assert {k: form[k] for k in SQL} == SQL
    assert client.put(f"/api/own/{pid}", json=dict(form, answer="SELECT name FROM Meal WHERE price < 5")).is_success
    assert run("SELECT name FROM Meal WHERE price < 4")
    assert "error" in client.post("/api/own", json=dict(SQL, answer="SELECT nope FROM Meal")).json()["detail"]
    endless = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT COUNT(*) FROM n"
    assert client.post("/api/own", json=dict(SQL, answer=endless)).status_code == 422


def test_own_python_problem_survives_a_round_trip(client):
    text = "9. Add\nEasy\nAdd them.\n\nExample 1:\nInput: nums = [1,2], more = 'a'\nOutput: 3\nExplanation: 1 + 2.\n\nConstraints:\n1 <= len(nums)"
    body = dict(statement=text, code="def add(self, nums: List[int], more: str) -> int:", tests="add([5], 'b') == 5\nadd([], 'c') == 0")
    pid = client.post("/api/own", json=body).json()["id"]
    before = client.app.state.catalog.problems[pid]
    assert client.put(f"/api/own/{pid}", json=client.get(f"/api/own/{pid}").json()).is_success
    after = client.app.state.catalog.problems[pid]
    assert {k: v for k, v in before.items()} == {k: v for k, v in after.items()}


def test_hasty_notes_become_a_form(client, monkeypatch):
    said = []

    async def reply(model, prompt, schema=None, **rest):
        said.append(prompt)
        if schema is None:
            return "```python\nclass Solution:\n    def two_sum(self, nums, target):\n        return [0, 2]\n```"
        return json.dumps(dict(title="Two Sum", statement="Find two numbers.", function="two sum", inputs=[dict(name="nums", type="List[int]"), dict(name="target", type="int")],
                               returns="List[int]", limits=["2 <= len(nums)"],
                               examples=[dict(values=["nums = [2, 7]", "9"], output="[0, 1]", why="2 + 7"), dict(values=["broken("], output="?", why="")]))
    monkeypatch.setattr(ai, "chat", reply)
    nid = client.post("/api/notes", json=dict(text="arr n targt find 2 nos sum = targt retrn idx")).json()["id"]
    d = client.post(f"/api/notes/{nid}/draft", json={}).json()
    assert "targt" in said[0] and d["ai"] and len(d["warnings"]) == 3 and "gives [0, 2], not [0, 1]" in d["warnings"][1] and d["form"]["kind"] == "python"
    pid = client.post("/api/own", json=dict(d["form"])).json()["id"]
    p = client.get(f"/api/problems/{pid}").json()
    assert p["function"] == "two_sum" and p["examples"][0]["output"] == [0, 1] and p["constraints"] == ["2 <= len(nums)"]
    assert client.get("/api/notes").json()[0]["text"].startswith("arr n")


def test_notes_without_ai_keep_the_words(client):
    nid = client.post("/api/notes", json=dict(text="find employees with salary > dept avg, tables emp dept")).json()["id"]
    d = client.post(f"/api/notes/{nid}/draft", json={}).json()
    assert not d["ai"] and d["form"]["kind"] == "sql" and "dept avg" in d["form"]["statement"]
    client.put(f"/api/notes/{nid}", json=dict(text="new"))
    assert client.get("/api/notes").json()[0]["text"] == "new"
    assert client.delete(f"/api/notes/{nid}").is_success and client.get("/api/notes").json() == []


def test_sql_notes_are_checked_before_they_are_shown():
    d = dict(title="Pay", statement="s", tables=[dict(name="Emp loyee", columns=[dict(name="id", type="INT"), dict(name="full name", type="TEXT")], rows=[[1, "O'Hara"], [2, None], [3]])],
             answer="SELECT full_name FROM Emp_loyee")
    form, warnings = notes.sql_form(d)
    assert "'O''Hara'" in form["tables"] and len(warnings) == 1
    assert custom.build_sql("a", "b", form["tables"], form["answer"])["tests"][0]["expected"] == [["O'Hara"], [None]]
    assert "still needs a change" in notes.sql_form(dict(d, answer="SELECT x FROM y"))[1][1]


def test_help_finds_pages_without_the_ai(client):
    r = client.post("/api/help/ask", json=dict(text="how does kadane work on negative values")).json()
    assert not r["ai"] and r["sources"][0]["id"] == "kadane"


def test_replay_draws_nodes_grids_and_calls(client):
    m = client.get("/api/methods/rewire-links").json()
    t = client.post("/api/trace", json=m["demo"]).json()
    assert t["shapes"] and any("before" in names for s in t["shapes"] for names in s["marks"].values())
    m = client.get("/api/methods/tree-depth-first").json()
    t = client.post("/api/trace", json=m["demo"]).json()
    assert max(len(s["calls"]) for s in t["steps"]) >= 3
    m = client.get("/api/methods/grid-dp").json()
    t = client.post("/api/trace", json=m["demo"]).json()
    assert t["steps"][-1]["vars"]["best"]["grid"][-1][-1] == "7"


def test_notes_about_nodes_get_node_types():
    d = dict(title="reverse_list", statement="s", function="turn", inputs=[dict(name="head", type="List[int]")], returns="List[int]", limits=[], examples=[dict(values=["1", "2"], output="[2, 1]", why="")])
    form, names, examples, unread, _ = notes.python_form(d, "singly linkd list revrse")
    assert form["code"].endswith("(self, head: Optional[ListNode]) -> Optional[ListNode]:") and form["title"] == "Reverse List" and examples[0][0] == [[1, 2]] and not unread
    assert notes.guess("emp table id nme salry deptid , dept table") == "sql" and notes.guess("find max in arr") == "python"
    assert notes.guess("students tbl marks tbl avg") == "sql" and notes.guess("use hash table find order") == "python"


# Found in review on 2026-12-26.

def test_app_starts_again_after_saving_an_sql_problem(tmp_path, monkeypatch, loaded):
    def catalog(_):
        fresh = copy.copy(loaded)
        fresh.problems = dict(loaded.problems)
        return fresh
    monkeypatch.setattr(main, "Catalog", catalog)
    for _ in range(2):
        with TestClient(create_app(tmp_path, CONTENT, "t"), base_url="http://127.0.0.1", headers={"X-Joase-Token": "t"}) as c:
            assert c.post("/api/own", json=SQL).is_success


def test_changing_a_question_makes_it_unsolved(client):
    pid = client.post("/api/own", json=SQL).json()["id"]
    assert client.post(f"/api/problems/{pid}/run", json=dict(code=SQL["answer"], mode="submit")).json()["passed"]
    client.put(f"/api/own/{pid}", json=dict(SQL, title="Another title"))
    assert client.get(f"/api/problems/{pid}").json()["solved"]
    client.put(f"/api/own/{pid}", json=dict(SQL, answer="SELECT name FROM Meal WHERE price < 5"))
    p = client.get(f"/api/problems/{pid}").json()
    assert not p["solved"] and p["solution"] is None


def test_result_for_a_changed_question_is_not_saved(client, monkeypatch):
    pid = client.post("/api/own", json=SQL).json()["id"]
    real = main.runner.execute

    def slow(*args):
        client.app.state.catalog.problems[pid] = dict(client.app.state.catalog.problems[pid])
        return real(*args)
    monkeypatch.setattr(main.runner, "execute", slow)
    r = client.post(f"/api/problems/{pid}/run", json=dict(code=SQL["answer"], mode="submit"))
    assert r.status_code == 409 and not client.get(f"/api/problems/{pid}").json()["solved"]


def test_solving_after_the_interview_changes_nothing(client):
    i = client.post("/api/interviews", json=dict(level="easy", count=1)).json()
    pid = i["problems"][0]["id"]
    client.post(f"/api/interviews/{i['id']}/finish")
    client.post(f"/api/problems/{pid}/run", json=dict(code=solution(client, pid), mode="submit"))
    assert client.get("/api/interviews").json()[0]["solved"] == 0


def test_own_tables_keep_their_rules_and_relations(client):
    p = custom.build_sql("a", "b", "CREATE TABLE A (name TEXT COLLATE NOCASE); INSERT INTO A VALUES ('ANN');", "SELECT * FROM A WHERE name = 'ann'")
    assert p["tests"][0]["expected"] == [["ANN"]]
    tables = "CREATE TABLE Guest (id INT, name TEXT); CREATE TABLE Meal (guest_id INT, dish TEXT);" + "".join(f"INSERT INTO Guest VALUES ({i}, 'g{i}'); INSERT INTO Meal VALUES ({i}, 'd');" for i in range(9))
    p = custom.build_sql("a", "b", tables, "SELECT dish FROM Meal")
    for t in p["tests"]:
        data = t["args"][0]
        assert {m[0] for m in data["Meal"]} <= {g[0] for g in data["Guest"]}


def test_revealed_solution_is_not_solved_today(client):
    for _ in range(4):
        client.post("/api/problems/two-price-tags/hint")
    client.post("/api/problems/two-price-tags/run", json=dict(code=solution(client, "two-price-tags"), mode="submit"))
    assert client.get("/api/progress").json()["today"]["solved"] == 0


def test_spaces_inside_of_text_survive():
    assert custom.read_input('s = "a  b"', ["s"]) == ["a  b"]
    page = custom.read_page('1. T\nEasy\nx\n\nExample 1:\nInput: s = "a  b",\n k = 2\nOutput: [1,\n 2]', ["s", "k"])
    assert page[3][0]["args"] == ["a  b", 2] and page[3][0]["expected"] == [1, 2]


def test_replay_of_a_change_ends_with_the_table():
    from joase_api import sql
    shown = sql.stages([dict(name="T", columns=[["x", "INT"]])], "DELETE FROM T WHERE x = 2 RETURNING x", dict(T=[[1], [2], [3]]), "SELECT x FROM T")
    assert shown["stages"][-1]["rows"] == [[1], [3]]


def test_study_lists_are_complete(client):
    every = client.get("/api/problems").json()
    assert {x["id"]: sum(x["id"] in p["lists"] for p in every) for x in client.get("/api/lists").json()} == {"first-75": 75, "core-150": 150, "sql-50": 50}


def test_two_way_links_have_no_arrows(client):
    assert client.get("/api/problems/fragile-delivery").json()["network"]["one_way"] is False
    assert client.get("/api/problems/kiln-checklist").json()["network"]["one_way"] is True


def test_idea_is_shown_on_an_example_where_something_happens(client):
    from joase_api import learn
    problems = client.app.state.catalog.problems
    assert len(learn.show_idea(problems["round-trip-by-car"])["steps"]) > 5
    titles = [s["title"] for s in learn.show_idea(problems["prune-mailing-cards"])["stages"]]
    assert titles == ["The table before", "The table afterwards"]


def test_type_hints_tell_the_truth(client):
    starter = lambda pid: client.get(f"/api/problems/{pid}").json()["starter"]
    assert "-> None:" in starter("turn-the-beads") and "-> Any:" in starter("folded-map")
    assert "List[List[List[Optional[int]]]]" in starter("neighbour-on-the-right") and "-> List[int]:" in starter("two-price-tags")


# Found in the second review on 2026-12-26.

def test_own_tables_keep_values_keys_and_worked_out_columns():
    p = custom.build_sql("a", "b", "CREATE TABLE T (x REAL); INSERT INTO T VALUES (0.0000004);", "SELECT COUNT(*) FROM T WHERE x > 0")
    assert p["tests"][0]["expected"] == [[1]]
    p = custom.build_sql("a", "b", "CREATE TABLE t (a INT, b INT GENERATED ALWAYS AS (2 * a)); INSERT INTO t(a) VALUES (3);", "SELECT b FROM t")
    assert p["tests"][0]["expected"] == [[6]]
    tables = "CREATE TABLE dept (code INT PRIMARY KEY); CREATE TABLE employee (id INT, manager INT NOT NULL REFERENCES dept);" + "".join(f"INSERT INTO dept VALUES ({i}); INSERT INTO employee VALUES ({i}, {i});" for i in range(9))
    for t in custom.build_sql("a", "b", tables, "SELECT manager FROM employee")["tests"]:
        data = t["args"][0]
        assert {e[1] for e in data["employee"]} <= {d[0] for d in data["dept"]}


def test_interview_counts_after_an_attempt_was_deleted(client):
    a = client.post("/api/problems/two-price-tags/run", json=dict(code="x = 1", mode="submit")).json()["attempt_id"]
    i = client.post("/api/interviews", json=dict(level="easy", count=1)).json()
    client.delete(f"/api/attempts/{a}")
    pid = i["problems"][0]["id"]
    client.post(f"/api/problems/{pid}/run", json=dict(code=solution(client, pid), mode="submit"))
    assert client.post(f"/api/interviews/{i['id']}/finish").json()["solved"] == 1


def test_words_for_true_and_empty_texts_are_understood():
    assert notes.literal('"false"', "bool") == (True, False) and notes.literal("Yes", "bool") == (True, True) and not notes.literal("7", "bool")[0]
    form, _ = notes.sql_form(dict(title="t", statement="s", answer="SELECT 1", tables=[dict(name="T", columns=[dict(name="s", type="TEXT")], rows=[[""], [None], ["NULL"]])]))
    assert form["tables"].count("NULL") == 2 and "('')" in form["tables"]


def test_list_that_holds_itself_can_be_replayed():
    from joase_api import runner
    r = runner.replay("def f(n):\n a = []\n a.append(a)\n return len(a)", "f", [1])
    assert r["error"] is None and r["result"]["v"] == "1"
    assert runner.replay("def f(a):\n i = -1\n return a[i]", "f", [list(range(150))])["steps"][-1]["vars"]["a"]["size"] == 150


def test_inner_errors_reach_the_page_as_a_sentence(client, monkeypatch):
    monkeypatch.setattr(client.app.state.store, "connect", lambda: 1 / 0)
    r = client.get("/api/progress", headers={"Origin": "http://tauri.localhost"})
    assert r.status_code == 500 and "went wrong" in r.json()["detail"] and r.headers["access-control-allow-origin"] == "http://tauri.localhost"
