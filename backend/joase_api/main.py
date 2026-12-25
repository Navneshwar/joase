import asyncio
from datetime import datetime, timedelta, date
import difflib
import hmac
import json
from typing import Literal

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictBool
from starlette.concurrency import run_in_threadpool

from . import ai, custom, memory, review, runner
from .content import Catalog
from .db import DEFAULTS, MODELS, Store, progress, settings

ORIGINS = ["http://localhost:1420","http://127.0.0.1:1420","http://tauri.localhost","tauri://localhost"]
OK = {"ok":True}


class Code(BaseModel):
    code: str


class Run(Code):
    mode: Literal["run","submit"]


class Replay(Code):
    args: list | None = None


class Demo(Code):
    function: str
    args: list
    kinds: list[Literal["list","lists","tree"] | None] | None = None


class Hint(BaseModel):
    step: int | None = None


class Correction(BaseModel):
    type: str


class Chat(BaseModel):
    problem_id: str
    message: str


class Own(BaseModel):
    title: str = Field("", max_length=120)
    statement: str = Field(max_length=40000)
    code: str = Field(max_length=5000)
    tests: str = Field("", max_length=200000)
    link: str = Field("", max_length=500)
    any_order: bool = False


class Confirm(BaseModel):
    confirm: StrictBool


class Settings(BaseModel):
    knight: Literal["milanese","gothic","traveller","toy"]
    knight_size: Literal["small","large","hidden"]
    reduced_motion: bool
    quality: Literal["low","high"]
    ai: bool


def taken(solved, total):
    """A camp turns gold at three quarters of its problems."""
    return total>0 and solved*4>=total*3


def public(cfg):
    return {k:cfg[k] for k in DEFAULTS}


def attempt(db, aid):
    row = db.execute("SELECT * FROM attempts WHERE id=?",(aid,)).fetchone()
    if row is None:
        raise HTTPException(404,"Attempt not found.")
    return row


def checklist(db):
    rows = db.execute("""SELECT label,COUNT(*) AS n FROM
        (SELECT DISTINCT label,problem,day FROM attempts WHERE label IS NOT NULL AND label!='other')
        GROUP BY label ORDER BY n DESC,label LIMIT 3""")
    return [memory.TITLES[r["label"]] for r in rows]


def row_for(db, p, hide=False):
    r = progress(db,p["id"])
    tried = db.execute("SELECT 1 FROM attempts WHERE problem=? LIMIT 1",(p["id"],)).fetchone()
    return dict(id=p["id"],title=p["title"],topic=None if hide else p["topic"],difficulty=p["difficulty"],
                status=review.status(r,tried,review.today()))


def journal(db):
    groups = []
    day = date.fromisoformat(review.today())
    for key,title in memory.TITLES.items():
        history = []
        recent, previous = set(),set()
        rows = db.execute("""SELECT a.*, EXISTS(SELECT 1 FROM attempts b WHERE b.problem=a.problem
            AND b.id>a.id AND b.passed=1 AND b.mode='submit') AS later FROM attempts a
            WHERE a.label=? ORDER BY id DESC""",(key,))
        for r in rows:
            age = (day-date.fromisoformat(r["day"])).days
            if 0<=age<14:
                (recent if age<7 else previous).add((r["problem"],r["day"]))
            failure = json.loads(r["failure"])
            history.append(dict(id=r["id"],problem_id=r["problem"],problem=r["title"],at=r["at"],
                                code=r["code"],error=None if failure["kind"]=="wrong_answer" else failure["error"],later_passed=bool(r["later"])))
        groups.append(dict(type=key,title=title,count=memory.episodes(db,key),improving=len(recent)<len(previous),
                           attempts=history))
    return dict(mistakes=groups)


async def fill_vectors(store,model):
    with store.connect() as db:
        rows = db.execute("""SELECT id,description FROM attempts WHERE label!='other'
                             AND vector IS NULL ORDER BY id DESC LIMIT 64""").fetchall()
    if rows:
        vectors = await ai.embed(model,[r["description"] for r in rows])
        with store.connect() as db:
            db.executemany("UPDATE attempts SET vector=? WHERE id=? AND description=?",
                           [(json.dumps(v),r["id"],r["description"]) for r,v in zip(rows,vectors)])
    return len(rows)


def create_app(data, content, token):
    if not token:
        raise ValueError("A start token is required.")
    secret = token.encode()
    app = FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    store = app.state.store = Store(data)
    catalog = Catalog(content)
    with store.connect() as db:
        for r in db.execute("SELECT data FROM custom ORDER BY at, id"):
            own = json.loads(r["data"])
            own.setdefault("params", custom.signature(own["starter"])[1])
            catalog.problems[own["id"]] = own
    backfill_lock = asyncio.Lock()
    resets = [0]

    async def backfill(model):
        if backfill_lock.locked():
            return
        async with backfill_lock:
            try:
                while await asyncio.wait_for(fill_vectors(store,model),ai.BUDGET) == 64:
                    await asyncio.sleep(0)
            except (httpx.HTTPError,ValueError,TypeError,KeyError,TimeoutError):
                return

    async def model_status(cfg, background):
        result = await ai.status(cfg)
        if result["status"] == "ready":
            background.add_task(backfill,cfg["embed_model"])
        return result

    def problem(pid):
        if pid not in catalog.problems:
            raise HTTPException(404,"Problem not found.")
        return catalog.problems[pid]

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse({"detail":"The request contains an invalid or missing value."},422)

    @app.middleware("http")
    async def authenticate(request: Request, call_next):
        provided = request.headers.get("x-joase-token","").encode()
        if not hmac.compare_digest(secret,provided):
            return JSONResponse({"detail":"A valid JOASE token is required."},401)
        return await call_next(request)

    app.add_middleware(CORSMiddleware, allow_origins=ORIGINS,allow_headers=["X-Joase-Token","Content-Type"],
                       allow_methods=["GET","PUT","PATCH","POST","DELETE"])

    @app.middleware("http")
    async def host(request: Request, call_next):
        hosts = request.headers.getlist("host")
        name, _, port = (hosts[0] if len(hosts)==1 else "").partition(":")
        if name.lower() not in ("localhost","127.0.0.1") or (port and not port.isascii()) or (port and not port.isdigit()):
            return JSONResponse({"detail":"Unknown host."},400)
        return await call_next(request)

    @app.get("/api/health")
    def health():
        return OK

    @app.get("/api/ai-status")
    async def ai_status(background: BackgroundTasks):
        with store.connect() as db:
            cfg = settings(db)
        return await model_status(cfg,background)

    @app.get("/api/settings")
    def get_settings():
        with store.connect() as db:
            return public(settings(db))

    @app.put("/api/settings")
    def set_settings(body: Settings):
        with store.connect() as db:
            db.executemany("UPDATE settings SET value=? WHERE key=?",[(json.dumps(v),k) for k,v in body.model_dump().items()])
            return public(settings(db))

    @app.get("/api/mistake-types")
    def mistake_types():
        return [dict(id=k,title=v) for k,v in memory.TITLES.items()]

    @app.get("/api/state")
    async def state(background: BackgroundTasks):
        with store.connect() as db:
            cfg = settings(db)
            topics = []
            for t in catalog.topics.values():
                rows = [row_for(db,p) for p in catalog.problems.values() if p["topic"]==t["id"]]
                solved = sum(bool(progress(db,r["id"])["solved"]) for r in rows)
                topics.append(dict(id=t["id"],title=t["title"],available=True,solved=solved,total=len(rows),gold=taken(solved,len(rows))))
            due = [dict(r,topic=None) for r in (row_for(db,p) for p in catalog.problems.values()) if r["status"]=="due"]
            current = next((t["id"] for t in topics if not t["gold"]),topics[-1]["id"] if topics else None)
            last = db.execute("SELECT * FROM attempts ORDER BY id DESC LIMIT 1").fetchone()
            matches = memory.matches(db,last) if last else []
        return dict(topics=topics,due=due,current_topic=current,reminder=memory.reminder(matches[0] if matches else None),
                    settings=public(cfg),ai=await model_status(cfg,background))

    @app.get("/api/topics/{pid}")
    def topic(pid: str):
        if pid not in catalog.topics:
            raise HTTPException(404,"Topic not found.")
        t = catalog.topics[pid]
        with store.connect() as db:
            return dict(id=pid,title=t["title"],lesson=t["lesson"],demo=t["demo"],
                        problems=[row_for(db,p) for p in catalog.problems.values() if p["topic"]==pid])

    @app.get("/api/own")
    def own_problems():
        with store.connect() as db:
            return [row_for(db,p) for p in catalog.problems.values() if p["topic"]==custom.TOPIC]

    @app.post("/api/own")
    def add_own(body: Own):
        try:
            p = custom.build(**body.model_dump())
        except ValueError as exc:
            raise HTTPException(422,str(exc)) from None
        with store.connect() as db:
            db.execute("INSERT INTO custom(id,data) VALUES(?,?)",(p["id"],json.dumps(p)))
        catalog.problems[p["id"]] = p
        return dict(id=p["id"])

    @app.delete("/api/own/{pid}")
    def delete_own(pid: str):
        if problem(pid)["topic"] != custom.TOPIC:
            raise HTTPException(409,"Only problems you added can be deleted.")
        with store.connect() as db:
            db.execute("DELETE FROM custom WHERE id=?",(pid,))
            db.execute("DELETE FROM progress WHERE problem=?",(pid,))
        del catalog.problems[pid]
        return OK

    @app.get("/api/problems/{pid}")
    def get_problem(pid: str, review: bool=False):
        p = problem(pid)
        with store.connect() as db:
            r = progress(db,pid)
            submitted = db.execute("SELECT 1 FROM attempts WHERE problem=? AND mode='submit'",(pid,)).fetchone()
            steps = p["hints"]+[p["solution"]]*bool(p["solution"])
            return dict(**row_for(db,p,review),link=None if review else p.get("link"),hint_steps=len(steps),statement=p["statement"],examples=p["examples"],function=p["function"],params=p["params"],constraints=p.get("constraints",[]),
                        starter=p["starter"],code=p["starter"] if r["code"] is None else r["code"],
                        hints=[dict(step=i+1,text=h) for i,h in enumerate(steps[:r["help"]])],
                        checklist=[] if submitted else checklist(db),solution_open=r["help"]==4)

    @app.put("/api/problems/{pid}/draft")
    def draft(pid: str, body: Code):
        problem(pid)
        with store.connect() as db:
            progress(db,pid)
            db.execute("UPDATE progress SET code=? WHERE problem=?",(body.code,pid))
        return OK

    @app.post("/api/problems/{pid}/hint")
    def hint(pid: str, body: Hint | None = None):
        p = problem(pid)
        with store.connect() as db:
            r = progress(db,pid)
            steps = p["hints"]+[p["solution"]]*bool(p["solution"])
            # A repeated click asks for the same step again, so it cannot unlock two.
            wanted = body.step if body and body.step else r["help"]+1
            step = max(1,min(len(steps),r["help"]+1,wanted))
            db.execute("UPDATE progress SET help=MAX(help,?) WHERE problem=?",(step,pid))
            if step==4 and r["help"]<4 and not r["solved"]:
                db.execute("UPDATE progress SET revealed=? WHERE problem=?",(review.today(),pid))
        return dict(step=step,text=steps[step-1],move="think" if step==1 else "point")

    @app.post("/api/problems/{pid}/run")
    async def run(pid: str, body: Run):
        p = problem(pid)
        started = resets[0]
        cases = [c for c in p["tests"] if body.mode=="submit" or c["visible"]]
        result = await run_in_threadpool(runner.execute,body.code,p["function"],cases,p["compare"],p.get("kinds"),p.get("nodes_out",False))
        failure = result["failure"]
        label = None
        if failure:
            label = memory.known(p,body.mode,result) or memory.rule(failure,result.get("small_only",False))
            if not label:
                # Small models named 2 of 30 known mistakes correctly, so an unknown one stays unnamed.
                label = "other"
        result.pop("small_only",None)
        result.pop("digest",None)
        passed = result["passed"]
        move = "block" if failure else "slash" if body.mode=="run" else "combo"
        aid = label_data = None
        earned = []
        day = review.today()
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if started != resets[0] or pid not in catalog.problems:
                raise HTTPException(409,"This was deleted while your code ran, so the result was not saved.")
            r = progress(db,pid)
            if failure or body.mode=="submit":
                old = db.execute("SELECT code FROM attempts WHERE problem=? ORDER BY id DESC LIMIT 1",(pid,)).fetchone()
                diff = "\n".join(difflib.unified_diff((old[0] if old else p["starter"]).splitlines(),body.code.splitlines(),lineterm=""))
                description = f"{memory.TITLES[label]}: {failure['error'][:200]}" if label else None
                aid = db.execute("""INSERT INTO attempts(problem,topic,title,at,day,code,diff,mode,passed,
                    failure,help,label,description,ms) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (pid,p["topic"],p["title"],datetime.now().astimezone().isoformat(),day,body.code,diff,body.mode,passed,
                     json.dumps(failure),max(r["help"],r["pointer_used"]),label,description,result["ms"])).lastrowid
                if label:
                    label_data = dict(type=label,title=memory.TITLES[label],count=memory.episodes(db,label))
                if body.mode=="submit":
                    if review.after_submit(db,r,passed,day):
                        move = "cheer"
                    if passed and progress(db,pid)["solved"]:
                        db.execute("UPDATE attempts SET qualified=1 WHERE id=?",(aid,))
                        earned = memory.beaten(db,catalog,pid)
            group = [q["id"] for q in catalog.problems.values() if q["topic"]==p["topic"]]
            solved = sum(bool(progress(db,q)["solved"]) for q in group)
        return dict(**result,attempt_id=aid,move=move,label=label_data,beaten=earned,gold=p["topic"]!=custom.TOPIC and taken(solved,len(group)))

    @app.post("/api/attempts/{aid}/pointer")
    async def pointer(aid: int):
        with store.connect() as db:
            a = attempt(db,aid)
            if a["passed"]:
                raise HTTPException(409,"Choose a failed attempt.")
            cfg = settings(db)
            p = problem(a["problem"])
            r = progress(db,p["id"])
            step = max(1,r["help"])
            db.execute("UPDATE progress SET pointer_used=1 WHERE problem=?",(p["id"],))
            hints = p["hints"][:step]
            entries = memory.matches(db,a)
        choice = len(hints)-1, entries[0] if entries else None, "point","written"
        try:
            async with asyncio.timeout(ai.BUDGET):
                if cfg["ai"] and cfg["embed_model"]:
                    try:
                        await fill_vectors(store,cfg["embed_model"])
                        with store.connect() as db:
                            entries = memory.matches(db,attempt(db,aid))
                    except (httpx.HTTPError,ValueError,KeyError,TypeError):
                        pass
                choice = await ai.pointer(cfg["chat_model"] if cfg["ai"] else "",dict(problem=p["statement"],
                            code=a["code"],failure=json.loads(a["failure"])),hints,entries)
        except TimeoutError:
            pass
        index,past,move,source = choice
        return dict(text=hints[index],reminder=memory.reminder(past),move=move,source=source)

    @app.post("/api/problems/{pid}/trace")
    def problem_trace(pid: str, body: Replay):
        p = problem(pid)
        args = body.args if body.args is not None else next(c["args"] for c in p["tests"] if c["visible"])
        return runner.replay(body.code,p["function"],args,p.get("kinds"))

    @app.post("/api/trace")
    def demo(body: Demo):
        return runner.replay(body.code,body.function,body.args,body.kinds)

    @app.get("/api/journal")
    def get_journal():
        with store.connect() as db:
            return journal(db)

    @app.patch("/api/attempts/{aid}/label")
    def correct(aid: int, body: Correction):
        with store.connect() as db:
            a = attempt(db,aid)
            if a["passed"] or body.type not in memory.TITLES:
                raise HTTPException(422,"Choose a listed mistake type for a failed attempt.")
            db.execute("UPDATE attempts SET corrected=1,label=?,description=?,vector=NULL WHERE id=?",
                       (body.type,memory.TITLES[body.type],aid))
        return OK

    @app.delete("/api/attempts/{aid}")
    def delete(aid: int):
        with store.connect() as db:
            attempt(db,aid)
            db.execute("DELETE FROM attempts WHERE id=?",(aid,))
        return OK

    @app.post("/api/chat")
    async def chat(body: Chat):
        p = problem(body.problem_id)
        with store.connect() as db:
            r = progress(db,p["id"])
            if not r["solved"] and r["help"]!=4:
                raise HTTPException(409,"Solve the problem or open the solution first.")
            cfg = settings(db)
        if cfg["ai"] and cfg["chat_model"]:
            try:
                msg = await asyncio.wait_for(ai.chat(cfg["chat_model"],json.dumps(dict(task="You are a friendly coach. Answer the learner's message in at most four short sentences with simple words. Use the problem and their Python code.",problem=p["statement"],
                          code=r["code"],message=body.message))),ai.BUDGET)
                return dict(text=f"AI, may be wrong. {msg}",move="think")
            except (httpx.HTTPError,ValueError,KeyError,TypeError,TimeoutError):
                pass
        return dict(text="Chat is unavailable. You can still use the written hints.",move="think")

    @app.get("/api/export")
    def export():
        with store.connect() as db:
            db.execute("BEGIN")
            data = {k:[dict(r) for r in db.execute(f"SELECT * FROM {k}")] for k in ("settings","attempts","progress","custom")}
        return JSONResponse(data,headers={"Content-Disposition":'attachment; filename="joase.json"'})

    @app.delete("/api/data")
    def reset(body: Confirm):
        if not body.confirm:
            raise HTTPException(400,"Confirm deletion first.")
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            resets[0] += 1
            db.execute("DELETE FROM attempts")
            db.execute("DELETE FROM progress")
            db.execute("DELETE FROM custom")
            for pid in [k for k,p in catalog.problems.items() if p["topic"]==custom.TOPIC]:
                del catalog.problems[pid]
            db.executemany("UPDATE settings SET value=? WHERE key=?",[(json.dumps(v),k) for k,v in
                           dict(DEFAULTS,**MODELS).items()])
        return OK

    return app

