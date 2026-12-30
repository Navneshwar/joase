import asyncio
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

from joase_api import ai, memory, review
from joase_api.check_content import check
from joase_api.db import Store
from test_backend import client, ROOT, GOOD, BAD, run


def test_contract_and_data(client):
    assert client.get("/api/topics/arrays").json().keys()=={"id","title","lesson","demo","problems"}
    settings = client.get("/api/settings").json()
    assert client.put("/api/settings",json=dict(settings,ai=False)).json()["ai"] is False
    assert client.get("/api/ai-status").json()["status"]=="off"
    assert client.put("/api/problems/echo/draft",json={"code":""}).is_success
    p = client.get("/api/problems/echo").json()
    assert p.keys()==set(("id title topic difficulty statement examples function starter code status hints hint_steps link params constraints checklist solution_open again interview "
        "lists kinds network scene method method_title asked lang solved tables columns time space solution remark").split())
    assert p["code"]==""
    r = run(client,"def solve(x): return 0","run")
    assert r.keys()==set("attempt_id passed tests_passed tests_total failure stdout ms move label beaten gold seconds".split())
    assert r["failure"].keys()==set("kind input expected actual error line".split())
    assert client.get("/api/export").json()["attempts"][0]["code"]=="def solve(x): return 0"
    assert client.delete(f"/api/attempts/{r['attempt_id']}").is_success
    assert client.request("DELETE","/api/data",json={"confirm":False}).status_code==400
    assert client.request("DELETE","/api/data",json={"confirm":True}).is_success
    assert client.get("/api/settings").json()==settings


def test_new_questions_take_no_camp_away():
    from joase_api.main import camp_needs
    assert [camp_needs(n) for n in (0,1,4,9,21,22,138)]==[0,1,3,7,16,16,16]


def test_review_dates(client,monkeypatch):
    day = "2027-01-01"
    monkeypatch.setattr(review,"today",lambda:day)
    for _ in range(4):
        client.post("/api/problems/echo/hint")
    run(client,GOOD)
    day = "2027-01-02"
    assert client.get("/api/state").json()["due"][0]["topic"] is None
    assert run(client,GOOD)["move"]=="cheer"
    def schedule():
        with client.app.state.store.connect() as db:
            return tuple(db.execute("SELECT level,due FROM progress WHERE problem='echo'").fetchone())
    assert schedule()==(1,"2027-01-05")
    day = "2027-01-05"
    run(client,BAD)
    assert schedule()==(0,"2027-01-06")


def test_merged_memory(client):
    r = run(client,BAD)
    with client.app.state.store.connect() as db:
        a = db.execute("SELECT * FROM attempts").fetchone()
        def insert(pid, topic, label, vec):
            fields = dict(a)
            fields.update(problem=pid,topic=topic,label=label,vector=json.dumps(vec))
            fields.pop("id")
            db.execute(f"INSERT INTO attempts({','.join(fields)}) VALUES({','.join('?' for _ in fields)})",tuple(fields.values()))
        db.execute("UPDATE attempts SET vector='[1,0]'")
        insert("exact","arrays","missed_empty",[0,1])
        insert("similar","stack","wrong_start",[1,0])
        insert("neither","stack","wrong_loop",[0,1])
        insert("unreliable","stack","other",[1,0])
        entries = memory.matches(db,db.execute("SELECT * FROM attempts WHERE id=?",(r["attempt_id"],)).fetchone())
        assert {e["label"] for e in entries}=={"missed_empty","wrong_start"}
        assert len(entries)==2


def test_model_validation(monkeypatch):
    responses = iter(['{"hint":3,"past":99,"move":"slash"}','{"hint":0,"past":null,"move":"slash"}'])
    async def reply(*args):
        return next(responses)
    monkeypatch.setattr(ai,"chat",reply)
    assert asyncio.run(ai.pointer("m",{},["written"],[]))==(0,None,"think","ai")
    responses = iter(['{"type":"misread","line":99,"confidence":1}']*2)


def test_deadline_spans_both_model_calls(client,monkeypatch):
    calls = []
    async def slow(*args):
        calls.append(1)
        await asyncio.sleep(.05 if len(calls)==1 else 5)
        return "broken"
    monkeypatch.setattr(ai,"chat",slow)
    monkeypatch.setattr(ai,"BUDGET",.1)
    with client.app.state.store.connect() as db:
        db.execute("UPDATE settings SET value=? WHERE key='chat_model'",(json.dumps("test"),))
        db.execute("UPDATE settings SET value='\"\"' WHERE key='embed_model'")
    aid = run(client,BAD)["attempt_id"]
    import time
    started = time.monotonic()
    assert client.post(f"/api/attempts/{aid}/pointer").json()["source"]=="written"
    assert len(calls)==2 and time.monotonic()-started<.5


def test_model_return_backfills_missing_vectors(client,monkeypatch):
    aid = run(client,BAD)["attempt_id"]
    async def local(path, body=None):
        if path=="/api/tags":
            return {"models":[{"name":"chat"},{"name":"embed"}]}
        assert path=="/api/embed" and body["model"]=="embed"
        assert all("def solve" not in desc for desc in body["input"])
        return {"embeddings":[[1.0,0.0] for desc in body["input"]]}
    monkeypatch.setattr(ai,"request",local)
    with client.app.state.store.connect() as db:
        db.executemany("UPDATE settings SET value=? WHERE key=?",[(json.dumps(v),v+"_model") for v in ("chat","embed")])
    assert client.get("/api/ai-status").json()["status"]=="ready"
    with client.app.state.store.connect() as db:
        assert json.loads(db.execute("SELECT vector FROM attempts WHERE id=?",(aid,)).fetchone()[0])==[1.,0.]


def test_backup(tmp_path):
    db = sqlite3.connect(tmp_path/"joase.sqlite3")
    db.execute("CREATE TABLE prior(value)")
    db.execute("INSERT INTO prior VALUES (17)")
    db.commit()
    db.close()
    store = Store(tmp_path)
    with store.connect() as db:
        assert db.execute("PRAGMA journal_mode").fetchone()[0]=="wal"
        assert db.execute("PRAGMA user_version").fetchone()[0]>0
    path, = tmp_path.glob("joase-????-??-??-*.sqlite3")
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT value FROM prior").fetchone()[0]==17


def test_checker_and_cli(tmp_path):
    assert check(ROOT)==[]
    proc = subprocess.Popen([sys.executable,"-m","joase_api","--port","0","--content",str(ROOT),
                             "--data",str(tmp_path/"[日本] test")],env={**os.environ,"JOASE_TOKEN":"test"},
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        stdout,stderr = proc.communicate(timeout=8)
        assert proc.returncode==0,stderr
        assert stdout.decode().split()[0]=="JOASE_READY"
        assert int(stdout.decode().split()[1])>0
    finally:
        proc.kill()
        proc.wait()


@pytest.mark.parametrize("origin,allowed",[("http://localhost:1420",True),("http://127.0.0.1:1420",True),
    ("http://tauri.localhost",True),("tauri://localhost",True),("https://untrusted.test",False)])
def test_cors(client,origin,allowed):
    r = client.options("/api/state",headers={"Origin":origin,"Access-Control-Request-Method":"GET",
                                              "Access-Control-Request-Headers":"X-Joase-Token"})
    assert (r.headers.get("access-control-allow-origin")==origin)==allowed



def test_packed_problems_are_the_same(tmp_path):
    from joase_api.content import PACKED, Catalog
    import shutil
    shutil.copytree(ROOT, tmp_path/"c")
    loose = Catalog(tmp_path/"c")
    (tmp_path/"c"/PACKED).write_text(json.dumps(loose.problems), encoding="utf8")
    shutil.rmtree(tmp_path/"c"/"problems")
    assert Catalog(tmp_path/"c").problems == loose.problems
