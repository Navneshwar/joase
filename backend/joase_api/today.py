"""What to do today: a short plan from the interview date, the study list, the reviews and the weak spots."""
from collections import Counter
from datetime import date, timedelta
import math

from . import cards, interview, learn, review
from .db import settings

GAMES = [("bug", "Break the code", "Find the input that proves a bug."), ("build", "Rebuild the solution", "Put loose lines back in order."),
         ("computer", "Be the computer", "Say what each line does to a variable."), ("cost", "Guess the cost", "Judge how fast some code is.")]


def pace(cfg, every, day, lists):
    """How the list and the date fit together, or None without a list."""
    plan = next((x for x in lists if x["id"] == cfg["focus"]), None)
    rows = [r for r in every if plan and plan["id"] in r["lists"]]
    left = sum(not r["solved"] for r in rows)
    days = (date.fromisoformat(cfg["exam"]) - date.fromisoformat(day)).days if cfg["exam"] else None
    if not plan and days is None:
        return None
    need = None
    if plan and days is not None and days > 0:
        # The last fifth of the time belongs to reviews and tests.
        need = math.ceil(left / max(1, math.floor(days * .8)))
    finish = (date.fromisoformat(day) + timedelta(max(0, math.ceil(left / cfg["goal"]) - 1))).isoformat() if plan and left else None
    return dict(list=plan["title"] if plan else None, total=len(rows), left=left if plan else None, days=days, need=need, goal=cfg["goal"], finish=finish)


def in_order(catalog, every, wanted):
    """The best next questions first. After every three solved in a topic, the next topic joins in, so that topics mix and nobody
    spends weeks on one. In each topic the level rises with what is solved there."""
    order = {t: i for i, t in enumerate(t for t in catalog.topics)}
    first = {}
    for t, i in order.items():
        first.setdefault(catalog.topics[t].get("track", "python"), i)
    solved = Counter(r["topic"] for r in every if r["solved"])

    def key(r):
        n, level = solved[r["topic"]], review.LEVELS.index(r["difficulty"])
        fit = 0 if n < 3 else 1 if n < 10 else 1 + (n % 4 == 0)  # easy, then medium, then a hard one now and then
        place = order[r["topic"]] - first[catalog.topics[r["topic"]].get("track", "python")]
        return r["status"] != "tried", n // 3 + place, abs(level - fit), level
    return sorted(wanted, key=key)


def build(db, catalog, track, rows, methods, pages):
    cfg, day = settings(db), review.today()
    interview.close_old(db)
    every = rows(db, [p for p in catalog.problems.values() if p["topic"] in catalog.topics])
    held = interview.running(db)
    did = learn.practised(db).get(day, dict(runs=0, solved=0))
    steps = []

    def step(name, title, why, done, button, minutes, **place):
        steps.append(dict(id=name, title=title, why=why, done=done, button=button, minutes=minutes, place=place))
    if held:
        step("running", "Finish your running interview", "The clock is running.", False, "Go back to it", 0, screen="interview")
    due = [r for r in every if r["status"] == "due" and r["id"] not in held]
    reviewed = db.execute("SELECT COUNT(DISTINCT problem) FROM attempts a WHERE day=? AND counted=1 AND EXISTS(SELECT 1 FROM attempts b WHERE b.problem=a.problem AND b.counted=1 AND b.id<a.id)", (day,)).fetchone()[0]
    if due:
        step("review", f"Review {len(due)} {'question' if len(due) == 1 else 'questions'}", "You solved these before. Doing it again just before you forget makes it stay.", False,
             due[0]["title"], 10 * min(3, len(due)), screen="solve", problem=due[0]["id"], review=True)
    elif reviewed:
        step("review", "Reviews", f"{reviewed} done today.", True, "", 0, screen="questions")
    last = {r["id"]: r["last"] for r in db.execute("SELECT id, last FROM cards")}
    left_cards = cards.queue(db, track, methods, pages)
    if left_cards or any(last.get(i) == day for i in cards.deck(db, track, methods, pages)):
        n = len(left_cards)
        step("cards", f"Go through {n} {'card' if n == 1 else 'cards'}" if n else "Flashcards", "Two minutes to keep methods and costs in your head.", not n, "Start", math.ceil(n * .3), screen="train", game="cards")
    # Theory joins the plan once the learner has opened that deck.
    if any(i.startswith("theory-") for i in last):
        n = len(cards.queue(db, "theory", methods, pages, catalog.theory))
        step("theory", f"Go through {n} theory {'card' if n == 1 else 'cards'}" if n else "Theory cards", "Databases, systems, networks: short questions that open many interviews.", not n, "Start", math.ceil(n * .4), screen="train", game="cards", id="theory")
    wanted = [r for r in every if r["asked"] and r["id"] not in held and not r["solved"] and r["status"] in ("new", "tried") and (cfg["focus"] in r["lists"] if cfg["focus"] else r["lang"] == track)]
    peeked = {r["problem"] for r in db.execute("SELECT problem FROM progress WHERE revealed=?", (day,))}
    wanted = [r for r in wanted if r["id"] not in peeked]
    wanted = in_order(catalog, every, wanted)
    open_now = max(0, cfg["goal"] - did["solved"])
    if wanted or not open_now:
        step("new", f"Solve {open_now} more" if did["solved"] and open_now else f"Solve {cfg['goal']} {'question' if cfg['goal'] == 1 else 'questions'}", f"{did['solved']} done today. Reviews count too.", not open_now,
             wanted[0]["title"] if wanted else "Pick one", 25 * open_now, **(dict(screen="solve", problem=wanted[0]["id"], review=False) if wanted else dict(screen="questions")))
    number = date.fromisoformat(day).toordinal()
    days = (date.fromisoformat(cfg["exam"]) - date.fromisoformat(day)).days if cfg["exam"] else None
    tests_today = interview.real(db, day)
    enough = sum(r["solved"] for r in every) >= 10
    if tests_today or (enough and (number % 7 == 6 or (days is not None and 0 <= days <= 14 and number % 2 == 0))):
        step("test", "Take a test", "Three questions and a clock." + (f" Your interview is in {days} {'day' if days == 1 else 'days'}." if days else ""), bool(tests_today), "Open the tests", 75, screen="interview", tests=True)
    elif track == "python" and number % 2:
        key, title, about = GAMES[number // 2 % len(GAMES)]
        done = db.execute("SELECT 1 FROM training WHERE game=? AND day=?", (key, day)).fetchone()
        step("game", title, about, bool(done), "Play", 5, screen="train", game=key)
    else:
        learned = {r["problem"]: r["day"] for r in db.execute("SELECT problem, MAX(day) AS day FROM training WHERE game='tool' AND won=1 GROUP BY problem")}
        done = next((t for t in pages.values() if learned.get(t["id"]) == day and t["track"] == track), None)
        fresh = done or next((t for t in pages.values() if t["track"] == track and t["id"] not in learned), None)
        if fresh:
            step("tool", f"Learn a pro tool: {fresh['title']}", "One short rewrite.", bool(done), "Open it", 5, screen="learn", tool=fresh["id"])
    return dict(day=day, steps=steps, plan=pace(cfg, every, day, catalog.lists), minutes=sum(s["minutes"] for s in steps if not s["done"]))


def add(app, store, catalog, rows):
    @app.get("/api/today")
    def today(track: str = "python"):
        with store.connect() as db:
            return build(db, catalog, "sql" if track == "sql" else "python", rows, app.state.methods, app.state.tools)
