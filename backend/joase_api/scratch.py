"""The scratchpad: any program or query, for example one from class. Run it, watch it, have it explained."""
import asyncio
import json
from typing import Literal

import httpx
from pydantic import BaseModel, Field

from . import ai, runner
from .db import settings


class Pad(BaseModel):
    code: str = Field(max_length=50000)
    input: str = Field("", max_length=20000)
    lang: Literal["python", "sql"] = "python"


def add(app, store):
    def run(body, trace=False):
        if body.lang == "sql":
            return runner.replay(body.code, "", [{}], None, [dict(name="", columns=[])])
        return runner.script(body.code, body.input.splitlines(), trace)

    @app.post("/api/scratch")
    def once(body: Pad):
        return run(body)

    @app.post("/api/scratch/watch")
    def watch(body: Pad):
        return run(body, True)

    @app.post("/api/scratch/explain")
    async def explain(body: Pad):
        with store.connect() as db:
            cfg = settings(db)
        if not (cfg["ai"] and cfg["chat_model"]):
            return dict(text="The AI is turned off. Watch the code step by step instead.", ai=False)
        # The real output keeps a small model from guessing one.
        seen = await asyncio.to_thread(run, body)
        real = json.dumps([s["rows"][:5] for s in seen.get("stages", [])[-1:]]) if body.lang == "sql" else seen.get("output", "")[:1200]
        prompt = dict(task=f"Explain this {'SQLite query' if body.lang == 'sql' else 'Python program'} to a beginner. First say in one sentence what it does as a whole. Then go through its main parts in the order in which they run, as a list with '- ' and at most 7 short points. "
                           "Use simple words. Use the real output, never invent one. If there is an error, say what causes it and how to repair it.",
                      code=body.code[:8000], real_output=real, error=seen.get("error"))
        try:
            text = await asyncio.wait_for(ai.chat(cfg["chat_model"], json.dumps(prompt), length=420, budget=60, heat=.2), 60)
            return dict(text=text.strip(), ai=True)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, TimeoutError):
            return dict(text="The AI did not answer. Watch the code step by step instead.", ai=False)
