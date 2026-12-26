import asyncio
import json
import math
import httpx

BASE = "http://127.0.0.1:11434"
BUDGET = 8
KEEP = "30m"  # loading from a USB drive takes over a minute, so keep the model ready


async def request(path, body=None, budget=BUDGET):
    async with httpx.AsyncClient(base_url=BASE,trust_env=False,timeout=httpx.Timeout(budget,connect=.4),
                                 follow_redirects=False) as client:
        r = await (client.get(path) if body is None else client.post(path,json=body))
        r.raise_for_status()
        return r.json()


async def status(cfg):
    names = dict(chat_model=cfg["chat_model"],embed_model=cfg["embed_model"])
    state = "off" if not cfg["ai"] else "no_model"
    if cfg["ai"] and all(names.values()):
        try:
            data = await asyncio.wait_for(request("/api/tags"), BUDGET)
            installed = {m["name"] for m in data["models"]}
            if all(n in installed or n+":latest" in installed for n in names.values()):
                state = "ready"
        except (httpx.HTTPError,TimeoutError,ValueError,KeyError,TypeError):
            state = "no_ollama"
    return dict(status=state,**names)


async def chat(model, prompt, schema=None, length=250, budget=BUDGET, heat=None):
    body = dict(model=model,stream=False,think=False,keep_alive=KEEP,messages=[dict(role="user",content=prompt)],options=dict(num_predict=length))
    if heat is not None:
        body["options"]["temperature"] = heat
    if schema:
        body["format"] = schema
    return (await request("/api/chat",body,budget))["message"]["content"]


def schema(fields):
    return dict(type="object",properties=fields,required=list(fields),additionalProperties=False)


async def choose(model, prompt, fields, validate):
    try:
        async with asyncio.timeout(BUDGET):
            for _ in range(2):
                try:
                    data = json.loads(await chat(model,json.dumps(prompt),schema(fields)))
                    if isinstance(data,dict) and data.keys()==fields.keys() and validate(data):
                        return data
                except (ValueError,KeyError,TypeError):
                    continue
    except (httpx.HTTPError,TimeoutError):
        pass
    return None


async def pointer(model, prompt, hints, entries):
    ids = [None]+[e["id"] for e in entries]
    fields = dict(hint=dict(type="integer",minimum=0,maximum=len(hints)-1),
                  past=dict(enum=ids),move=dict(enum=["think","point"]))
    def valid(d):
        return (type(d["hint"]) is int and 0<=d["hint"]<len(hints)
                and (d["past"] is None or type(d["past"]) is int) and d["past"] in ids
                and isinstance(d["move"],str))
    d = await choose(model,dict(**prompt,hints=hints,past=entries),fields,valid) if model else None
    if d is None:
        return len(hints)-1, entries[0] if entries else None, "point","written"
    move = d["move"] if d["move"] in ("think","point") else "think"
    return d["hint"],next((e for e in entries if e["id"]==d["past"]),entries[0] if entries else None),move,"ai"


async def embed(model, descriptions):
    result = await request("/api/embed", dict(model=model,input=descriptions,keep_alive=KEEP))
    vectors = result["embeddings"]
    if len(vectors)!=len(descriptions) or not all(isinstance(v,list) and v and
            all(type(x) in (int,float) and math.isfinite(x) for x in v) for v in vectors):
        raise ValueError("Invalid embeddings.")
    return vectors

