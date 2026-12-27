"""Training games, the race and the friend, on the real content."""
import json

import pytest

from joase_api import ai, friend, games, rules
from joase_api.content import Catalog  # noqa: F401
from test_learning import client, loaded, solution  # noqa: F401


def test_break_a_bug(client):  # noqa: F811
    b = client.get("/api/training/bug?problem_id=two-price-tags").json()
    assert "class Solution" in b["code"] and "#" not in b["code"]
    send = lambda text: client.post("/api/training/bug/two-price-tags/break", json=dict(name=b["name"], input=text))
    assert "limit" in send("[1], 2").json()["detail"] and send("[1, 2], 99").status_code == 422 and send("nonsense(").status_code == 422
    assert send("[1, 5, 9], 6").json()["broken"] is False
    r = send("prices=[3, 3], gift=6").json()
    assert r["broken"] and r["expected"] == [0, 1] and r["actual"] == [0, 0] and r["kind"]
    assert not client.post("/api/training/bug/two-price-tags/fix", json=dict(code=b["code"])).json()["passed"]
    assert client.get("/api/problems/two-price-tags").json()["solution"] is None
    assert client.post("/api/training/bug/two-price-tags/fix", json=dict(code=solution(client, "two-price-tags"))).json()["passed"]
    assert client.get("/api/problems/two-price-tags").json()["solution_open"]
    assert client.get("/api/training").json()["bug"] == dict(played=1, won=1)


def test_rebuild_and_give_up(client):  # noqa: F811
    p = client.app.state.catalog.problems["two-price-tags"]
    b = client.get("/api/training/build?problem_id=two-price-tags").json()
    head, body = games.pieces(p)
    assert b["head"] == head and sorted(b["pieces"]) == sorted(x.strip() for x in body) and b["pieces"] != [x.strip() for x in body]
    right = "\n".join(head + ["        " + x for x in body])
    assert not client.post("/api/training/build/two-price-tags", json=dict(code="\n".join(head + ["        " + x for x in b["pieces"]]))).json()["passed"]
    assert client.post("/api/training/build/two-price-tags", json=dict(code=right)).json()["passed"]
    q = client.get("/api/training/build?track=sql").json()
    assert q["tables"] and q["head"] == []
    g = client.post(f"/api/training/{q['problem']}/give-up", json=dict(game="build")).json()
    assert g["solution"] and client.get("/api/training").json()["build"] == dict(played=2, won=1)


def test_guess_the_cost_and_race(client):  # noqa: F811
    c = client.get("/api/training/cost").json()
    truth = client.app.state.catalog.problems[c["problem"]]["time"]
    r = client.post(f"/api/training/cost/{c['problem']}", json=dict(picked=truth)).json()
    assert r["right"] and any(m["steps"] for m in r["measured"])
    slow = "def two_price_tags(p, g):\n    for i in range(len(p)):\n        for j in range(i + 1, len(p)):\n            if p[i] + p[j] == g:\n                return [i, j]"
    assert client.post("/api/problems/two-price-tags/race", json=dict(code=slow)).status_code == 409
    client.post("/api/problems/two-price-tags/run", json=dict(code=solution(client, "two-price-tags"), mode="submit"))
    rows = client.post("/api/problems/two-price-tags/race", json=dict(code=slow)).json()
    big = [r for r in rows if r["mine"] and r["model"]][-1]
    assert big["size"] >= 10 and big["mine"] > 0 and [r["size"] for r in rows] == sorted(r["size"] for r in rows)
    assert client.post("/api/problems/two-price-tags/race", json=dict(code="x = 1")).status_code == 422


def test_limits_are_read():
    p = dict(params=["n"], tests=[dict(args=[n]) for n in (1, 2, 3, 4)], constraints=["1 ≤ n ≤ 2 · 10⁵"])
    assert rules.objection(p, [200000]) is None and "limit" in rules.objection(p, [200001]) and rules.objection(p, ["1"])
    assert rules.objection(dict(p, constraints=["n is __import__('os')"]), [3]) is None


def test_roasts_use_true_numbers(client):  # noqa: F811
    assert client.get("/api/roast").json()["burns"] == []
    for _ in range(6):
        client.post("/api/problems/two-price-tags/run", json=dict(code="def two_price_tags(p, g): return 7", mode="submit"))
    r = client.get("/api/roast").json()
    assert next(b for b in r["burns"] if b["id"] == "misses")["line"].startswith("100%") and 0 < r["score"] <= 100 and r["word"]
    cfg = client.get("/api/settings").json()
    assert cfg["roast"] == "cheeky" and client.put("/api/settings", json=dict(cfg, roast="savage")).status_code == 200
    assert "feed them" in json.dumps(client.get("/api/roast").json())


@pytest.fixture
def talk(client, monkeypatch):  # noqa: F811
    seen = []

    async def request(path, body=None, budget=0):
        if path in ("/api/tags", "/api/ps"):
            return dict(models=[dict(name=friend.TALKER)])
        seen.append(body)
        return dict(message=dict(content=json.dumps(dict(reply=talk.reply))))
    talk.reply = "Ha."
    monkeypatch.setattr(ai, "request", request)
    return lambda *texts: (client.post("/api/hang", json=dict(lines=[dict(who="me", text=t) for t in texts])).json(), seen)


def test_friend_is_kind_when_it_matters(talk):
    r, seen = talk("hello")
    assert r["text"] == "Ha." and seen[-1]["model"] == friend.TALKER and "Tease" in seen[-1]["messages"][0]["content"]
    r, seen = talk("I failed my test and feel really bad", "roast me")
    assert r["mood"] == "soft" and "Do not joke" in seen[-1]["messages"][0]["content"]
    n = len(seen)
    r, seen = talk("i want to die")
    assert r["mood"] == "care" and "14416" in r["text"] and len(seen) == n


def test_invented_numbers_never_reach_a_roast(client, talk):  # noqa: F811
    for _ in range(6):
        client.post("/api/problems/two-price-tags/run", json=dict(code="def two_price_tags(p, g): return 7", mode="submit"))
    assert friend.invented("You failed 9000 times", "100% failed") and not friend.invented("All 100% of them", "100% failed")


def test_the_knight_never_denies_being_a_program(talk):
    for text in ("are you an AI?", "r u real", "Are you human", "what are you", "am I talking to a bot"):
        r, seen = talk(text)
        assert "AI" in r["text"] and not seen, text
    assert talk("what are you doing")[0]["text"] == "Ha."


def test_old_jokes_are_noticed():
    lines = [friend.Line(who="knight", text="I lost my helmet in the lake again. What a day!")]
    assert friend.stale("I lost my helmet in the lake again! So sad.", lines) and not friend.stale("The dragon stole my sandwich.", lines)


def test_instructions_never_reach_the_chat():
    for text in ("Okay, user says 'you are so annoying'. Let me think how to roast them", "Okay, they asked for a roast. I need to use those true facts", "Must be 1-3 short sentences"):
        assert friend.LEAK.search(text)
    assert not friend.LEAK.search("I need to nap. They wanted pizza, I said noodles.") and friend.short("A. B! C? D. E.") == "A. B! C? D."


def test_jokes_do_not_repeat(client):  # noqa: F811
    lines = []
    for _ in friend.JOKES:
        lines += [dict(who="me", text="tell me a joke")]
        lines += [dict(who="knight", text=client.post("/api/hang", json=dict(lines=lines)).json()["text"])]
    assert {x["text"] for x in lines if x["who"] == "knight"} == set(friend.JOKES)


def test_race_on_a_single_number(client):  # noqa: F811
    """The size of such an input is the number itself. Its one value would leave only the largest test, which is too long to count."""
    code = solution(client, "prime-lockers")
    client.post("/api/problems/prime-lockers/run", json=dict(code=code, mode="submit"))
    rows = client.post("/api/problems/prime-lockers/race", json=dict(code=code)).json()
    assert len(rows) > 3 and all(r["number"] and r["mine"] == r["model"] and r["model"] for r in rows)
