import asyncio
import json
import os
import time
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from joase_api.check_content import same
from joase_api.main import create_app
from joase_api.runner import execute
from joase_api import ai, review

ROOT = Path(__file__).parent / "fixtures"
PROBLEM = json.loads((ROOT / "problems/echo/problem.json").read_text())
GOOD = "def solve(x): return x"
BAD = "def solve(x): return [1]"


@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / "my [é] 資料", ROOT, "clé".encode().hex())
    with TestClient(app, base_url="http://localhost", headers={"X-Joase-Token": "clé".encode().hex()}) as c:
        yield c


def run(c, code, mode="submit"):
    response = c.post("/api/problems/echo/run", json={"code": code, "mode": mode})
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize("code,line", [("x=1",1), ("\ndef renamed(x): pass",2), ("def solve(:",1), ("def solve(x):\n  raise ValueError('bad')",2)])
def test_errors(client, code, line):
    result = run(client, code)
    assert result["move"] == "block"
    assert result["failure"]["error"] and result["failure"]["line"] == line


@pytest.mark.parametrize("body,kind", [("while True: pass","timeout"), ("while True: print('a'*4096)","output"), ("x = bytearray(600*1024**2)","memory")])
def test_limits(client, body, kind):
    start = time.monotonic()
    result = run(client, "def solve(x):\n " + body)
    assert result["failure"]["kind"] == kind
    assert len(result["stdout"].encode()) <= 65536
    assert time.monotonic() - start < 7
    assert client.get("/api/health").json() == {"ok": True}


def test_descendant_cleanup(client, tmp_path):
    marker = tmp_path / "survived"
    child = f"import time,pathlib;time.sleep(.6);pathlib.Path({str(marker)!r}).touch()"
    code = f"import subprocess,sys\np=subprocess.Popen([sys.executable,'-c',{child!r}])\ndef solve(x): return x"
    assert run(client, code)["passed"]
    time.sleep(.8)
    assert not marker.exists()


def test_alias_and_print():
    args = [[3]]
    cases = [dict(args=args, expected=[3, 4])] * 2
    r = execute("def solve(x):\n print('資料 {}')\n x.append(4)\n return x", "solve", cases)
    assert r["tests_passed"] == 2 and "資料" in r["stdout"]


def test_study_loop(client):
    assert run(client, BAD, "run")["attempt_id"] is None
    for _ in range(2):
        r = run(client, BAD)
        assert r["label"] == {"type":"missed_empty","title":"Missed empty or single input","count":1}
    pointer = client.post(f"/api/attempts/{r['attempt_id']}/pointer").json()
    assert pointer["source"] == "written" and pointer["reminder"] is None
    assert client.patch(f"/api/attempts/{r['attempt_id']}/label", json={"type":"wrong_start"}).is_success
    assert run(client, GOOD)["move"] == "combo"
    assert client.get("/api/problems/echo?review=1").json()["topic"] is None
    for step in range(1,5):
        assert client.post("/api/problems/echo/hint").json()["step"] == step
    assert run(client, GOOD)["passed"]
    assert client.get("/api/problems/echo").json()["status"] == "solved"
    assert client.get("/api/state").json()["ai"]["status"] == "no_ollama"


def test_naming_a_mistake_gives_its_new_count(client):
    aid = run(client, BAD)["attempt_id"]
    named = client.patch(f"/api/attempts/{aid}/label", json={"type":"wrong_loop"})
    assert named.json() == {"type":"wrong_loop","title":"Wrong loop condition","count":1}


def test_mistake_types_say_which_language_they_fit(client):
    langs = {t["id"]:t["langs"] for t in client.get("/api/mistake-types").json()}
    assert langs["off_by_one"] == ["python"] and langs["wrong_join"] == ["sql"] and langs["misread"] == ["python","sql"]


def test_a_run_cut_off_by_a_limit_is_compared_by_its_first_failure():
    whole = [11,"wrong_answer",[[3,3],6],[1,1],"abc"]
    assert same(whole,[10,"wrong_answer",[[3,3],6],[1,1],None])  # too slow on a busy PC
    assert same([1,"memory",[2,2],None,"abc"],[1,"timeout",[2,2],None,None])  # an endless loop that fills a list
    assert not same(whole,[11,"wrong_answer",[[3,3],6],[1,1],"def"])
    assert not same(whole,[10,"wrong_answer",[[3,3],6],[0,1],None])
    assert not same(whole,[0,"timeout",[[3,3],6],None,None])
    assert same(None,None) and not same(whole,None)


def test_trace(client):
    code = "def solve(a):\n i=0\n b=[]\n b.append(a[i])\n return b[-1]"
    def replay(src):
        return client.post("/api/problems/echo/trace",json={"code":src}).json()
    step = replay(code)["steps"][-1]
    assert step["vars"]["b"]["t"] == "stack"
    assert step["pointers"] == [{"name":"i","list":"a","index":0}]
    assert replay(code.replace("return b[-1]", "k=b[i]\n return k"))["steps"][-1]["pointers"] == []
    trace = replay("def solve(x):\n while True:\n  pass")
    assert trace["truncated"] and len(trace["steps"]) == 2000


def test_auth(client):
    assert client.get("/api/state", headers={"X-Joase-Token":"bad"}).status_code == 401
    assert client.get("/api/state", headers={"Host":"evil.test"}).status_code == 400
    assert client.post("/api/chat",json={"problem_id":"echo","message":"?"}).status_code == 409


@pytest.mark.parametrize("broken", [True, False])
def test_model_failure(client, monkeypatch, broken):
    calls = []
    async def fail(*args, **kwargs):
        calls.append(1)
        if broken:
            raise httpx.ReadError("connection closed mid-stream")
        return "not JSON"
    monkeypatch.setattr(ai, "chat", fail)
    with client.app.state.store.connect() as db:
        db.execute("UPDATE settings SET value=? WHERE key='chat_model'", (json.dumps("test"),))
    r = run(client, BAD)
    start = time.monotonic()
    p = client.post(f"/api/attempts/{r['attempt_id']}/pointer").json()
    assert p["source"] == "written" and p["text"] in PROBLEM["hints"]
    assert time.monotonic()-start < 8.5
    assert len(calls) == (1 if broken else 2)


def test_review_intervals():
    assert [review.interval(i) for i in range(6)] == [1,3,7,14,30,30]

