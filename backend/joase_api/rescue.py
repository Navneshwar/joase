"""The rescue plan: what still helps when the interview is minutes or hours away. A timetable for exactly the time that is left."""
from typing import Literal

from fastapi import Query

from . import interview, memory

# The methods that carry most interviews, the most useful first.
FIRST = dict(python=["hash-lookup", "opposite-ends", "stretching-window", "breadth-first-search", "tree-depth-first", "binary-search", "matching-stack", "linear-dp", "sort-then-pick", "top-k", "prefix-sum", "intervals", "fast-and-slow", "choose-or-skip", "topological-sort", "grid-dp"],
             sql=["group-rows", "left-join", "filter-groups", "row-ranking", "anti-join", "named-steps", "running-totals", "neighbour-rows", "conditional-counting", "top-per-group", "date-work", "self-join"])
READ, SOLVE = 5, 20


def build(db, catalog, track, minutes, rows, methods):
    left, steps, end = minutes, [], []

    def step(title, why, length, button="", where=steps, **place):
        nonlocal left
        left -= length
        where.append(dict(title=title, why=why, minutes=length, button=button, place=place or None))
    # The end is planned first, because it is the part that people skip.
    if minutes >= 45:
        step("Stop learning", "Close the book. Drink some water, check your charger, camera and the link or the way. A calm head solves more than one more question.", 10, where=end)
    if minutes >= 90:
        step("Prepare what you say about yourself", "Say your answers aloud: who you are, one project, one problem you solved. Nearly every interview begins like this.", 10, "Open the questions", where=end,
             screen="learn", theory=next((t["id"] for t in catalog.theory if t["subject"] == "About you"), None))
    fit = [label for label in memory.TITLES if label != "other" and track in memory.langs(label)]
    if db.execute(f"SELECT 1 FROM attempts WHERE label IN ({",".join("?" * len(fit))}) LIMIT 1", fit).fetchone():
        step("Read your own mistakes", "They are the ones you will make again today, unless you have just seen them.", 5, "Open the journal", screen="journal")
    if left >= 50:
        step("Go through the flashcards", "Which method, what does it cost: the quickest way to wake up what you already know.", 10, "Start", screen="train", game="cards")
    held = interview.running(db)
    every = [r for r in rows(db, [p for p in catalog.problems.values() if p.get("asked") and p["id"] not in held]) if r["lang"] == track]
    for n, method in enumerate(FIRST[track], 1):
        if left < READ + SOLVE or method not in methods:
            break
        fits = [r for r in every if r["method"] == method and r["difficulty"] != "hard"]
        if not fits:
            continue
        # Something solved before gives confidence. Otherwise a question from a famous list, easy before medium.
        best = min(fits, key=lambda r: (not r["solved"], -len(r["lists"]), r["difficulty"] != "easy"))
        step(f"{methods[method]['title']}: read it", methods[method]["idea"], READ, "Open the page", screen="learn", method=method)
        step(f"Solve {best['title']}", "You solved it before. Do it once more from an empty page." if best["solved"] else "If you are stuck after ten minutes, look at the solution and go on. Today seeing it counts.", SOLVE, "Open it", screen="solve", problem=best["id"], review=False)
        if n % 3 == 0 and left >= READ + SOLVE + 5:
            step("Walk for five minutes", "Your head goes on sorting while you walk.", 5)
    if left >= 10 and steps:
        step("Repeat aloud", "For each method above say one sentence: when do I use it, and what does it cost?", left)
    elif left > 0:
        (steps or end)[-1]["minutes"] += left
    # The oldest rule of all comes last.
    plan, at = steps + end[::-1], 0
    for s in plan:
        s["at"] = at
        at += s["minutes"]
    return plan


def add(app, store, catalog, rows):
    @app.get("/api/rescue")
    def rescue(minutes: int = Query(ge=30, le=240), track: Literal["python", "sql"] = "python"):
        with store.connect() as db:
            return build(db, catalog, track, minutes, rows, app.state.methods)
