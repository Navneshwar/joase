"""The hydra: the learner's most frequent mistake as a monster with five heads. Every solved question that could cause the mistake cuts off a
head. The same mistake again, and all heads grow back. It is the rule for beaten mistakes in memory.py, only made visible."""
from typing import Literal

from . import interview, memory
from .report import CURE

HEADS = 5


def monsters(db, catalog, track):
    found = []
    for tag, cure in CURE.items():
        if track not in memory.langs(tag):
            continue
        happened, clean, _, wounds = memory.clean_since(db, catalog, tag)
        if happened:
            found.append(dict(label=tag, title=memory.TITLES[tag], cure=cure, times=memory.episodes(db, tag), cut=min(HEADS, len(clean)), done=clean, wounds=wounds))
    return sorted(found, key=lambda m: (-m["times"], m["title"]))


def add(app, store, catalog, rows):
    @app.get("/api/hydra")
    def hydra(track: Literal["python", "sql"] = "python"):
        with store.connect() as db:
            all_of_them = monsters(db, catalog, track)
            # The one that hurts most often stands in the way. The others wait.
            foe = next((m for m in all_of_them if m["cut"] < HEADS), None)
            hunt, first = [], []
            if foe:
                held = interview.running(db)
                # The question where it happened comes first, because solving it later would let the heads grow back.
                first = rows(db, [catalog.problems[i] for i in foe["wounds"] if i in catalog.problems and i not in held])
                fit = [p for p in catalog.problems.values() if p.get("asked") and bool(p.get("tables")) == (track == "sql") and foe["label"] in p["mistakes"] and p["id"] not in foe["done"] and p["id"] not in foe["wounds"] and p["id"] not in held]
                # Questions that were begun or are due first. The catalog is sorted from easy to hard.
                order = {"due": 0, "tried": 1, "new": 2}
                hunt = sorted((r for r in rows(db, fit) if r["status"] in order), key=lambda r: order[r["status"]])[:3]
            show = lambda m: {k: v for k, v in m.items() if k not in ("done", "wounds")}
            return dict(heads=HEADS, foe=show(foe) if foe else None, waiting=[show(m) for m in all_of_them if m["cut"] < HEADS and m is not foe],
                        beaten=[show(m) for m in all_of_them if m["cut"] == HEADS], hunt=hunt, first=first)
