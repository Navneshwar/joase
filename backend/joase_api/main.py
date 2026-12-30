import asyncio
from datetime import datetime, timedelta, date
import difflib
import hmac
import json
import logging
from typing import Literal

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictBool, field_validator
from starlette.concurrency import run_in_threadpool

from . import interview as interviews
from . import ai, cards, custom, friend, games, hydra, learn, memory, notebook, notes, report, rescue, review, runner, scratch, today, tools
from .content import Catalog
from .db import DEFAULTS, MODELS, Store, progress, settings

ORIGINS = ["http://localhost:1420","http://127.0.0.1:1420","http://tauri.localhost","tauri://localhost"]
OK = {"ok":True}


class Code(BaseModel):
    code: str


class Run(Code):
    mode: Literal["run","submit"]
    seconds: int = Field(0, ge=0, le=7200)  # working time since the last report


class Spent(BaseModel):
    seconds: int = Field(ge=0, le=7200)


class Replay(Code):
    args: list | None = None


class Demo(Code):
    function: str
    args: list
    kinds: list[Literal["list","lists","tree"] | None] | None = None
    tables: list[dict] | None = None


class Hint(BaseModel):
    step: int | None = None


class Correction(BaseModel):
    type: str


class Chat(BaseModel):
    problem_id: str
    message: str = Field(max_length=2000)


class Own(BaseModel):
    title: str = Field("", max_length=120)
    statement: str = Field(max_length=40000)
    code: str = Field("", max_length=5000)
    tests: str = Field("", max_length=200000)
    link: str = Field("", max_length=500)
    any_order: bool = False
    kind: Literal["python","sql"] = "python"
    tables: str = Field("", max_length=200000)
    answer: str = Field("", max_length=20000)


class Confirm(BaseModel):
    confirm: StrictBool


class Settings(BaseModel):
    knight: Literal["milanese","gothic","traveller","toy"]
    knight_size: Literal["small","large","hidden"]
    reduced_motion: bool
    quality: Literal["low","high"]
    ai: bool
    goal: int = Field(3, ge=1, le=20)
    roast: Literal["kind","cheeky","savage"] = "cheeky"
    exam: str = Field("", pattern=r"^(\d{4}-\d\d-\d\d)?$")
    focus: str = Field("", max_length=40)
    code_size: int = Field(15, ge=12, le=24)

    @field_validator("exam")
    @classmethod
    def real_day(cls, v):
        if v:
            date.fromisoformat(v)
        return v


def camp_needs(total):
    """A camp turns gold at three quarters of its problems, but 16 are always enough. So new questions never take a camp away."""
    return min((total*3+3)//4,16)


def public(cfg):
    return {k:cfg[k] for k in DEFAULTS}


def attempt(db, aid):
    row = db.execute("SELECT * FROM attempts WHERE id=?",(aid,)).fetchone()
    if row is None:
        raise HTTPException(404,"Attempt not found.")
    return row


def checklist(db, sql):
    rows = db.execute("""SELECT label,COUNT(*) AS n FROM
        (SELECT DISTINCT label,problem,day FROM attempts WHERE label IS NOT NULL AND label!='other')
        GROUP BY label ORDER BY n DESC,label""")
    fits = [r["label"] for r in rows if ("sql" if sql else "python") in memory.langs(r["label"])]
    return [memory.TITLES[label] for label in fits[:3]]


def rows_for(db, problems, hide=False):
    """List entries for many problems with two queries. A review does not show the topic or the method."""
    known = {r["problem"]:r for r in db.execute("SELECT * FROM progress")}
    tried = {r["problem"] for r in db.execute("SELECT DISTINCT problem FROM attempts")}
    day = review.today()
    empty = dict(due=None,revealed=None,solved=0,help=0,code=None)
    found = []
    for p in problems:
        r = known.get(p["id"],empty)
        found.append(dict(id=p["id"],title=p["title"],scene=p.get("scene"),topic=None if hide else p["topic"],method=None if hide else p.get("method"),
                          asked=p.get("asked"),lists=p.get("lists",[]),lang="sql" if p.get("tables") else "python",difficulty=p["difficulty"],solved=bool(r["solved"]),
                          status=review.status(r,p["id"] in tried or bool(r["code"] and r["code"].strip()!=p["starter"].strip()),day)))
    return found


def journal(db):
    groups, held = [], interviews.running(db)
    day = date.fromisoformat(review.today())
    for key,title in memory.TITLES.items():
        history = []
        recent, previous = set(),set()
        rows = db.execute("""SELECT a.*, EXISTS(SELECT 1 FROM attempts b WHERE b.problem=a.problem
            AND b.id>a.id AND b.old=a.old AND b.passed=1 AND b.mode='submit') AS later FROM attempts a
            WHERE a.label=? ORDER BY id DESC""",(key,))
        for r in rows:
            if r["problem"] in held:
                continue  # no old code of a question that is being asked right now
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
    catalog = app.state.catalog = Catalog(content)

    def load_own():
        for pid in [k for k,p in catalog.problems.items() if p["topic"]==custom.TOPIC]:
            del catalog.problems[pid]
        with store.connect() as db:
            for r in db.execute("SELECT data FROM custom ORDER BY at, id"):
                own = json.loads(r["data"])
                if "params" not in own:  # saved by an older version
                    own["params"] = custom.signature(own["starter"])[1]
                catalog.problems[own["id"]] = own

    def restored():
        resets[0] += 1
        load_own()

    load_own()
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

    def free_now(pid):
        """A question that is not part of the running interview. There, help and old answers are closed on every path."""
        with store.connect() as db:
            if pid in interviews.running(db):
                raise HTTPException(409,"This question belongs to your running interview. Finish that first.")
        return problem(pid)

    def again(r):
        return review.status(r,True,review.today()) == "due"

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse({"detail":"The request contains an invalid or missing value."},422)

    @app.middleware("http")
    async def authenticate(request: Request, call_next):
        provided = request.headers.get("x-joase-token","").encode()
        if not hmac.compare_digest(secret,provided):
            return JSONResponse({"detail":"A valid JOASE token is required."},401)
        try:
            return await call_next(request)
        except Exception:
            # Answered here, inside of the CORS layer. Otherwise the page believes the backend is gone.
            logging.getLogger("joase").exception("%s %s",request.method,request.url.path)
            return JSONResponse({"detail":"Something went wrong inside JOASE. Your work is saved. Try again, or open the app again."},500)

    app.add_middleware(CORSMiddleware, allow_origins=ORIGINS,allow_headers=["X-Joase-Token","Content-Type"],
                       allow_methods=["GET","PUT","PATCH","POST","DELETE"])

    @app.middleware("http")
    async def host(request: Request, call_next):
        hosts = request.headers.getlist("host")
        name, _, port = (hosts[0] if len(hosts)==1 else "").partition(":")
        if name.lower() not in ("localhost","127.0.0.1") or (port and not port.isascii()) or (port and not port.isdigit()):
            return JSONResponse({"detail":"Unknown host."},400)
        return await call_next(request)

    learn.add(app,store,catalog,problem,rows_for,free_now)
    interviews.add(app,store,catalog,rows_for)
    notes.add(app,store)
    games.add(app,store,catalog,problem,free_now)
    friend.add(app,store,catalog)
    tools.add(app,store,catalog,problem,rows_for)
    report.add(app,store,catalog,rows_for)
    cards.add(app,store,catalog.theory)
    today.add(app,store,catalog,rows_for)
    hydra.add(app,store,catalog,rows_for)
    rescue.add(app,store,catalog,rows_for)
    notebook.add(app,store,catalog,Settings,restored)
    scratch.add(app,store)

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
        return [dict(id=k,title=v,langs=memory.langs(k)) for k,v in memory.TITLES.items()]

    @app.get("/api/state")
    async def state(background: BackgroundTasks):
        with store.connect() as db:
            cfg = settings(db)
            topics = []
            every = rows_for(db,catalog.problems.values())
            for t in catalog.topics.values():
                rows = [r for r in every if r["topic"]==t["id"]]
                solved = sum(r["solved"] for r in rows)
                topics.append(dict(id=t["id"],title=t["title"],track=t.get("track","python"),available=True,solved=solved,total=len(rows),need=camp_needs(len(rows)),gold=0<camp_needs(len(rows))<=solved))
            due = [dict(r,topic=None,method=None) for r in every if r["status"]=="due"]
            current = next((t["id"] for t in topics if not t["gold"]),topics[-1]["id"] if topics else None)
            coming = {}
            held = interviews.running(db)
            # Solving it on the day its solution was read would prove nothing.
            shut = set(held) | {r["problem"] for r in db.execute("SELECT problem FROM progress WHERE revealed=?",(review.today(),))}
            for track in ("python","sql"):
                rows = [r for r in every if r["lang"]==track and r["asked"] and r["topic"] in catalog.topics]
                rows = today.in_order(catalog,every,[r for r in rows if r["status"] in ("new","tried") and r["id"] not in shut])
                if rows:
                    coming[track] = dict(rows[0],begun=rows[0]["status"]=="tried")
            last = db.execute("SELECT * FROM attempts ORDER BY id DESC LIMIT 1").fetchone()
            matches = memory.matches(db,last) if last else []
            days = learn.practised(db)
            done = dict(solved=days.get(review.today(),{}).get("solved",0),streak=learn.streak(days))
        return dict(topics=topics,due=due,next=coming,today=done,current_topic=current,reminder=memory.reminder(matches[0] if matches else None),
                    settings=public(cfg),ai=await model_status(cfg,background))

    @app.get("/api/topics/{pid}")
    def topic(pid: str):
        if pid not in catalog.topics:
            raise HTTPException(404,"Topic not found.")
        t = catalog.topics[pid]
        with store.connect() as db:
            return dict(id=pid,title=t["title"],lesson=t["lesson"],demo=t["demo"],
                        problems=rows_for(db,[p for p in catalog.problems.values() if p["topic"]==pid]))

    @app.get("/api/own")
    def own_problems():
        with store.connect() as db:
            return rows_for(db,[p for p in catalog.problems.values() if p["topic"]==custom.TOPIC])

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

    @app.get("/api/own/{pid}")
    def read_own(pid: str):
        if problem(pid)["topic"] != custom.TOPIC:
            raise HTTPException(409,"Only problems you added can be changed.")
        return custom.source(problem(pid))

    @app.put("/api/own/{pid}")
    def change_own(pid: str, body: Own):
        if problem(pid)["topic"] != custom.TOPIC:
            raise HTTPException(409,"Only problems you added can be changed.")
        try:
            p = dict(custom.build(**body.model_dump()),id=pid)
        except ValueError as exc:
            raise HTTPException(422,str(exc)) from None
        with store.connect() as db:
            db.execute("UPDATE custom SET data=? WHERE id=?",(json.dumps(p),pid))
            old = problem(pid)
            # Code for another function or language would be useless as a start.
            if (p["function"],p["params"],bool(p.get("tables"))) != (old["function"],old["params"],bool(old.get("tables"))):
                db.execute("UPDATE progress SET code=NULL WHERE problem=?",(pid,))
            # With other tests it is another question, so it is not solved any more.
            if any(p.get(k) != old.get(k) for k in ("function","compare","kinds","nodes_out","tables","tests","solution")):
                db.execute("UPDATE progress SET solved=0,help=0,revealed=NULL,level=0,due=NULL,pointer_used=0,redo=NULL WHERE problem=?",(pid,))
                db.execute("UPDATE attempts SET old=old+1 WHERE problem=?",(pid,))
        catalog.problems[pid] = p
        return dict(id=pid)

    @app.delete("/api/own/{pid}")
    def delete_own(pid: str):
        if problem(pid)["topic"] != custom.TOPIC:
            raise HTTPException(409,"Only problems you added can be deleted.")
        with store.connect() as db:
            db.execute("DELETE FROM custom WHERE id=?",(pid,))
            db.execute("DELETE FROM progress WHERE problem=?",(pid,))
            db.execute("DELETE FROM remarks WHERE problem=?",(pid,))
        del catalog.problems[pid]
        return OK

    @app.get("/api/problems/{pid}")
    def get_problem(pid: str, review: bool=False, interview: int | None=None):
        p = problem(pid)
        with store.connect() as db:
            # Keeps what was written in an interview, even if its time ran out on another page.
            interviews.close_old(db)
            r = progress(db,pid)
            code, fresh = r["code"], review and again(r)
            live = interviews.running(db).get(pid)
            if fresh:
                code = r["redo"]
            if interview is not None:
                # An interview begins with an empty editor and keeps its own drafts, so older code is neither shown nor lost.
                held = db.execute("SELECT drafts FROM interviews WHERE id=?",(interview,)).fetchone()
                code = json.loads(held["drafts"]).get(pid) if held else None
            submitted = db.execute("SELECT 1 FROM attempts WHERE problem=? AND mode='submit'",(pid,)).fetchone()
            steps = p["hints"]+[p["solution"]]*bool(p["solution"])
            hidden = fresh or live
            done = bool(r["solved"] or r["help"]==4) and not hidden
            note = db.execute("SELECT text FROM remarks WHERE problem=?",(pid,)).fetchone()
            shown = app.state.methods.get(p.get("method"))
            return dict(**rows_for(db,[p],review)[0],method_title=shown["title"] if shown and not review else None,time=p.get("time"),space=p.get("space"),
                        solution=p["solution"] if done else None,again=fresh,interview=live,remark=note["text"] if note and not hidden else "",link=None if review else p.get("link"),hint_steps=len(steps),statement=p["statement"],examples=p["examples"],function=p["function"],params=p["params"],constraints=p.get("constraints",[]),
                        tables=p.get("tables"),columns=p.get("columns"),kinds=None if p.get("kinds")=="design" else p.get("kinds"),network=p.get("network"),
                        starter=p["starter"],code=p["starter"] if code is None else code,
                        hints=[dict(step=i+1,text=h) for i,h in enumerate(steps[:0 if hidden else r["help"]])],
                        checklist=[] if submitted else checklist(db,bool(p.get("tables"))),solution_open=r["help"]==4 and not hidden)

    @app.put("/api/problems/{pid}/draft")
    def draft(pid: str, body: Code, interview: int | None=None, review: bool=False):
        problem(pid)
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            r = progress(db,pid)
            if interview is not None:
                held = db.execute("SELECT drafts, result FROM interviews WHERE id=?",(interview,)).fetchone()
                if held is None:
                    raise HTTPException(404,"Interview not found.")
                db.execute("UPDATE interviews SET drafts=? WHERE id=?",(json.dumps(dict(json.loads(held["drafts"]),**{pid:body.code})),interview))
                if held["result"]:  # the last words typed before the bell
                    db.execute("UPDATE progress SET code=? WHERE problem=? AND (code IS NULL OR code=?)",(body.code,pid,json.loads(held["drafts"]).get(pid)))
                return OK
            # A review that is due has its own draft, so it begins empty and the old code stays.
            db.execute(f"UPDATE progress SET {'redo' if review and again(r) else 'code'}=? WHERE problem=?",(body.code,pid))
        return OK

    @app.post("/api/problems/{pid}/hint")
    def hint(pid: str, body: Hint | None = None):
        p = free_now(pid)
        with store.connect() as db:
            r = progress(db,pid)
            steps = p["hints"]+[p["solution"]]*bool(p["solution"])
            # A repeated click asks for the same step again, so it cannot unlock two.
            wanted = body.step if body and body.step else r["help"]+1
            step = max(1,min(len(steps),r["help"]+1,wanted))
            db.execute("UPDATE progress SET help=MAX(help,?) WHERE problem=?",(step,pid))
            if step==4 and (again(r) or (r["help"]<4 and not r["solved"])):
                # Tomorrow it comes back as a review, as the knight promises. A review keeps its own date and what was typed.
                db.execute("UPDATE progress SET revealed=?,due=COALESCE(due,?),code=COALESCE(redo,code),redo=NULL WHERE problem=?",
                           (review.today(),(date.fromisoformat(review.today())+timedelta(1)).isoformat(),pid))
        return dict(step=step,text=steps[step-1],move="think" if step==1 else "point")

    @app.post("/api/problems/{pid}/run")
    async def run(pid: str, body: Run):
        p = problem(pid)
        started = resets[0]
        received = datetime.now().astimezone()
        cases = [c for c in p["tests"] if body.mode=="submit" or c["visible"]]
        result = await run_in_threadpool(runner.execute,body.code,p["function"],cases,p["compare"],p.get("kinds"),p.get("nodes_out",False),p.get("tables"),p.get("after"))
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
            if catalog.problems[pid] is not p:
                raise HTTPException(409,"This question was changed while your code ran. Run it again.")
            r = progress(db,pid)
            if not r["solved"]:
                db.execute("UPDATE progress SET seconds=seconds+? WHERE problem=?",(body.seconds,pid))
            if failure or body.mode=="submit":
                old = db.execute("SELECT code FROM attempts WHERE problem=? ORDER BY id DESC LIMIT 1",(pid,)).fetchone()
                diff = "\n".join(difflib.unified_diff((old[0] if old else p["starter"]).splitlines(),body.code.splitlines(),lineterm=""))
                description = f"{memory.TITLES[label]}: {failure['error'][:200]}" if label else None
                aid = db.execute("""INSERT INTO attempts(problem,topic,title,at,day,code,diff,mode,passed,
                    failure,help,label,description,ms) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (pid,p["topic"],p["title"],received.isoformat(),day,body.code,diff,body.mode,passed,
                     json.dumps(failure),max(r["help"],r["pointer_used"]),label,description,result["ms"])).lastrowid
                if label:
                    label_data = dict(type=label,title=memory.TITLES[label],count=memory.episodes(db,label))
                if body.mode=="submit":
                    due = again(r)
                    if due and pid not in interviews.running(db):
                        db.execute("UPDATE progress SET code=?,redo=NULL WHERE problem=?",(body.code,pid))
                    if review.after_submit(db,r,passed,day):
                        move = "cheer"
                    if passed and progress(db,pid)["solved"]:
                        # The daily goal wants a first solve or a finished review, not the same code once more.
                        db.execute("UPDATE attempts SET qualified=1,counted=?,seconds=? WHERE id=?",(not r["solved"] or due,None if r["solved"] else r["seconds"]+body.seconds,aid))
                        earned = memory.beaten(db,catalog,pid)
            else:
                db.execute("INSERT INTO activity VALUES(?,1) ON CONFLICT(day) DO UPDATE SET runs=runs+1",(day,))
            group = [q["id"] for q in catalog.problems.values() if q["topic"]==p["topic"]]
            solved = sum(bool(progress(db,q)["solved"]) for q in group)
        return dict(**result,seconds=None if r["solved"] else r["seconds"]+body.seconds,attempt_id=aid,move=move,label=label_data,beaten=earned,gold=p["topic"]!=custom.TOPIC and solved>=camp_needs(len(group)))

    @app.post("/api/problems/{pid}/time")
    def spent(pid: str, body: Spent):
        """Working time that did not end in a run."""
        problem(pid)
        with store.connect() as db:
            progress(db,pid)
            db.execute("UPDATE progress SET seconds=seconds+? WHERE problem=? AND solved=0",(body.seconds,pid))
        return OK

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
        args = body.args if body.args is not None else learn.smallest(p)
        return runner.replay(body.code,p["function"],args,p.get("kinds"),p.get("tables"),p.get("after"))

    @app.post("/api/trace")
    def demo(body: Demo):
        return runner.replay(body.code,body.function,body.args,body.kinds,body.tables)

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
            return dict(type=body.type,title=memory.TITLES[body.type],count=memory.episodes(db,body.type))

    @app.delete("/api/attempts/{aid}")
    def delete(aid: int):
        with store.connect() as db:
            attempt(db,aid)
            db.execute("DELETE FROM attempts WHERE id=?",(aid,))
        return OK

    @app.post("/api/chat")
    async def chat(body: Chat):
        p = free_now(body.problem_id)
        with store.connect() as db:
            r = progress(db,p["id"])
            if not r["solved"] and r["help"]!=4:
                raise HTTPException(409,"Solve the problem or open the solution first.")
            cfg = settings(db)
        if cfg["ai"] and cfg["chat_model"]:
            try:
                msg = await asyncio.wait_for(ai.chat(cfg["chat_model"],json.dumps(dict(task="You are a friendly coach. Answer the learner's message in at most four short sentences with simple words. Use the problem and their "+("SQLite query. Do not talk about Python." if p.get("tables") else "Python code."),problem=p["statement"],
                          code=r["code"],message=body.message))),ai.BUDGET)
                return dict(text=f"AI, may be wrong. {msg}",move="think")
            except (httpx.HTTPError,ValueError,KeyError,TypeError,TimeoutError):
                pass
        return dict(text="Chat is unavailable. You can still use the written hints.",move="think")

    @app.get("/api/export")
    def export():
        with store.connect() as db:
            db.execute("BEGIN")
            data = {k:[dict(r) for r in db.execute(f"SELECT * FROM {k}")] for k in ("settings","attempts","progress","custom","notes","remarks","quiz","interviews","training","activity","cards")}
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
            for table in ("custom","notes","remarks","quiz","interviews","training","activity","cards"):
                db.execute(f"DELETE FROM {table}")
            for pid in [k for k,p in catalog.problems.items() if p["topic"]==custom.TOPIC]:
                del catalog.problems[pid]
            db.executemany("UPDATE settings SET value=? WHERE key=?",[(json.dumps(v),k) for k,v in
                           dict(DEFAULTS,**MODELS).items()])
        # The safety copies made before an update hold the same history.
        for copy in store.path.parent.glob("joase-*.sqlite3"):
            copy.unlink(missing_ok=True)
        return OK

    return app

