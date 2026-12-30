"""Challenge a friend, the hydra and the rescue plan, on the real content."""
import pytest
from fastapi import HTTPException

from joase_api import hydra, interview, rescue

from test_journeys import run
from test_learning import client, loaded, solution  # noqa: F401


@pytest.mark.parametrize("given", [("python", 1, 75, [None, None, None]), ("sql", 71, 45, [3, None, 44]), ("python", 496, 120, [1, 2, 120]), ("python", 65535, 180, [0, 254, 7])])
def test_a_challenge_survives_the_way_to_a_friend(given):
    code = interview.challenge(*given)
    assert len(code) == 17 and interview.challenged(code) == given == interview.challenged(f" {code.lower().replace('-', ' ')} ")
    # One wrong sign is noticed, wherever it is.
    for i, c in enumerate(code):
        if c != "-":
            with pytest.raises(HTTPException):
                interview.challenged(code[:i] + ("2" if c != "2" else "3") + code[i + 1:])
    for bad in ("", "ABC", code + "2", "O" * 15, "Z" * 15):
        with pytest.raises(HTTPException):
            interview.challenged(bad)


def test_who_wins():
    assert interview.verdict([5, None, None], [None] * 3) == "won" and interview.verdict([1, 2, None], [3, 9, 70]) == "lost"
    assert interview.verdict([5, 20, None], [None, 6, 30]) == "won" and interview.verdict([5, 20, None], [20, 1, None]) == "draw"
    assert interview.verdict([None] * 3, [None] * 3) == "draw"


def test_two_friends_take_the_same_test(client):  # noqa: F811
    mine = client.post("/api/interviews", json=dict(test=7, minutes=60)).json()
    first = mine["problems"][0]["id"]
    assert mine["code"] is None and mine["verdict"] is None
    run(client, solution(client, first), pid=first)
    done = client.post(f"/api/interviews/{mine['id']}/finish").json()
    assert interview.challenged(done["code"]) == ("python", 7, 60, [1, None, None]) and done["rival"] is None
    # The friend types the code. Whatever else is chosen on the page does not matter.
    with client.app.state.store.connect() as db:
        db.execute("DELETE FROM interviews")  # another device
    theirs = client.post("/api/interviews", json=dict(track="sql", minutes=15, code=done["code"].lower())).json()
    assert [p["id"] for p in theirs["problems"]] == [p["id"] for p in mine["problems"]] and theirs["minutes"] == 60 and theirs["track"] == "python"
    end = client.post(f"/api/interviews/{theirs['id']}/finish").json()
    assert end["rival"] == [1, None, None] and end["verdict"] == "lost"
    # The answer goes back: whoever took the test already sees the result and does not start again.
    with client.app.state.store.connect() as db:
        db.execute("UPDATE interviews SET rival=NULL")
    answer = client.post("/api/interviews", json=dict(code=interview.challenge("python", 7, 60, [None] * 3))).json()
    assert answer["id"] == theirs["id"] and answer["finished"] and answer["verdict"] == "draw" and len(client.get("/api/interviews").json()) == 1
    with client.app.state.store.connect() as db:
        db.execute("UPDATE interviews SET rival='[1, null, null]'")
    assert client.post("/api/interviews", json=dict(code="23456-789AB-CDEFG")).status_code == 422
    assert "newer JOASE" in client.post("/api/interviews", json=dict(code=interview.challenge("python", 9999, 60, [None] * 3))).json()["detail"]
    copy = client.get("/api/export").json()
    assert client.post("/api/restore", json=dict(confirm=True, data=copy)).is_success
    assert client.get("/api/interviews").json()[0]["verdict"] == "lost"


def test_the_hydra_loses_heads_and_grows_them_again(client):  # noqa: F811
    empty = client.get("/api/hydra").json()
    assert empty["foe"] is None and empty["hunt"] == [] and empty["beaten"] == []
    c = client.app.state.catalog
    bad = next(p for p in c.problems.values() if p.get("asked") and not p.get("tables") and "off_by_one" in p["wrong"].values())
    slip = (c.root / "problems" / bad["id"] / next(n for n, label in bad["wrong"].items() if label == "off_by_one")).read_text(encoding="utf8")
    r = run(client, slip, pid=bad["id"])
    assert r["label"]["type"] == "off_by_one"
    h = client.get("/api/hydra").json()
    assert h["foe"]["label"] == "off_by_one" and h["foe"]["cut"] == 0 and h["foe"]["cure"] and 1 <= len(h["hunt"]) <= 3
    assert client.get("/api/hydra?track=sql").json()["foe"] is None
    # The question where it happened comes first and cuts off no head.
    assert [q["id"] for q in h["first"]] == [bad["id"]] and bad["id"] not in [q["id"] for q in h["hunt"]]
    run(client, solution(client, bad["id"]), pid=bad["id"])
    h = client.get("/api/hydra").json()
    assert h["first"] == [] and h["foe"]["cut"] == 0
    for n in range(1, hydra.HEADS + 1):
        prey = client.get("/api/hydra").json()["hunt"][0]["id"]
        last = run(client, solution(client, prey), pid=prey)
        h = client.get("/api/hydra").json()
        assert (h["foe"]["cut"] if n < hydra.HEADS else h["beaten"][0]["cut"]) == n
    assert h["foe"] is None and "off_by_one" in [b if isinstance(b, str) else b["type"] for b in last["beaten"]]
    run(client, slip, pid=bad["id"])
    assert client.get("/api/hydra").json()["foe"]["cut"] == 0


@pytest.mark.parametrize("track", ["python", "sql"])
@pytest.mark.parametrize("minutes", [30, 45, 60, 90, 120, 180, 240])
def test_a_rescue_plan_fills_exactly_the_time(client, track, minutes):  # noqa: F811
    plan = client.get(f"/api/rescue?minutes={minutes}&track={track}").json()
    assert sum(s["minutes"] for s in plan) == minutes and [s["at"] for s in plan] == [sum(x["minutes"] for x in plan[:i]) for i in range(len(plan))]
    assert all(s["minutes"] > 0 and bool(s["button"]) == bool(s["place"]) for s in plan)
    assert minutes < 45 or plan[-1]["title"] == "Stop learning"
    c = client.app.state.catalog
    asked = [s["place"]["problem"] for s in plan if s["place"] and s["place"]["screen"] == "solve"]
    assert asked and len(asked) == len(set(asked)) and all(bool(c.problems[i].get("tables")) == (track == "sql") for i in asked)
    assert set(rescue.FIRST[track]) <= set(client.app.state.methods)
    assert client.get("/api/rescue?minutes=5").status_code == 422
