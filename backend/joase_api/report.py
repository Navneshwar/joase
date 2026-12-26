"""The report: which level the learner has reached, how sure the numbers are, and what to work on next."""
from collections import Counter
from datetime import date
from statistics import median

from . import interview, learn, memory, review, tools

# Open requirements instead of a secret score: the learner sees exactly what the next level needs.
LEVELS = [
    ("Newcomer", "You are finding your way around.", {}),
    ("Beginner", "You can solve easy questions.", dict(solved=10, topics=3)),
    ("Builder", "You combine ideas and dare to try medium questions.", dict(solved=30, medium=8, topics=6)),
    ("Interview trainee", "You know most patterns. Now it is about speed and calm.", dict(solved=70, medium=30, topics=9, interviews=3)),
    ("Interview ready", "You solve medium questions alone and under time.", dict(solved=140, medium=70, hard=8, topics=12, interviews=10, alone=60)),
    ("Strong candidate", "Hard questions do not scare you.", dict(solved=240, medium=130, hard=25, topics=16, interviews=20, alone=70)),
]
NEEDS = dict(solved="Questions solved", medium="Medium questions solved", hard="Hard questions solved", topics="Topics with 2 or more solved", interviews="Tests and interviews finished", alone="Solved without the solution or the last hint, in percent")
CURE = dict(
    off_by_one="Before you run, say aloud the first and the last value of every index.",
    missed_empty="Try the empty and the single input first, before the examples.",
    wrong_start="Ask what the answer is for no items at all. That is the starting value.",
    wrong_loop="Say in one sentence what is true each time the loop begins.",
    pointer_not_moved="For every path through the loop, check that something moves.",
    changed_while_looping="Loop over a copy, or build a new list.",
    wrong_structure="Name the action you do most often, then pick the structure that makes it cheap.",
    too_slow="Read the limits first. Above 10,000 items, a loop in a loop is too slow.",
    misread="Work out the first example by hand before you type.",
    wrong_return="Read the return type once more just before you submit.",
    python_slip="Run the examples after each small step, not only at the end.",
    sql_slip="Build the query in steps: FROM and JOIN first, then WHERE, then the rest.",
    missed_null="Ask for each column whether it can be NULL.", wrong_join="Say which rows must stay even without a partner. Those need a LEFT JOIN.",
    wrong_group="Say what one row of the answer stands for. That is your GROUP BY.", wrong_duplicates="Check whether a join can repeat a row.", wrong_order="Look for the tie rule in the question.")


def percent(part, whole):
    return round(100 * part / whole) if whole else None


def build(db, catalog, pages, rows):
    every = [p for p in catalog.problems.values() if p["topic"] in catalog.topics]
    known = {r["problem"]: r for r in db.execute("SELECT * FROM progress")}
    solved = [p for p in every if known.get(p["id"]) and known[p["id"]]["solved"]]
    tries = db.execute("SELECT problem, passed, code, label, day FROM attempts WHERE mode='submit' ORDER BY id").fetchall()
    first = {}
    for t in tries:
        first.setdefault(t["problem"], bool(t["passed"]))
    held = interview.real(db)
    # Help opened after the first solve does not make that solve any less.
    helped = {r["problem"]: r["help"] for r in db.execute("SELECT problem, help FROM attempts WHERE qualified=1 ORDER BY id DESC")}
    alone = sum(helped.get(p["id"], known[p["id"]]["help"]) < 3 for p in solved)
    topics = Counter(p["topic"] for p in solved)
    have = dict(solved=len(solved), medium=sum(p["difficulty"] == "medium" for p in solved), hard=sum(p["difficulty"] == "hard" for p in solved),
                topics=sum(n >= 2 for n in topics.values()), interviews=held, alone=percent(alone, len(solved)) or 0)
    reached = 0
    # Every level needs all of its own points. Levels cannot be skipped.
    while reached + 1 < len(LEVELS) and all(have[k] >= n for k, n in LEVELS[reached + 1][2].items()):
        reached += 1
    after = LEVELS[reached + 1] if reached + 1 < len(LEVELS) else None
    quiz = db.execute("SELECT COUNT(*) AS n, COALESCE(SUM(correct),0) AS good FROM quiz").fetchone()
    bugs = db.execute("SELECT COUNT(*) AS n, COALESCE(SUM(won),0) AS good FROM training WHERE game='bug'").fetchone()
    skills = [dict(id=i, title=title, value=percent(a, n), of=n, about=about) for i, title, a, n, about in (
        ("first", "Right on the first try", sum(first.values()), len(first), "How many questions passed all tests the first time you ran them all."),
        ("alone", "Solved on your own", alone, len(solved), "Solved without the last hint and without the solution."),
        ("spot", "Finding the method", quiz["good"], quiz["n"], "Right answers in the quiz “Which method fits?”."),
        ("test", "Finding bugs", bugs["good"], bugs["n"], "Bugs you proved in “Break the code”."))]
    spent = {}
    for r in db.execute("SELECT problem, seconds FROM attempts WHERE counted=1 AND seconds>=30"):
        if r["problem"] in catalog.problems:
            spent.setdefault(catalog.problems[r["problem"]]["difficulty"], []).append(r["seconds"] / 60)
    times = [dict(level=k, minutes=round(median(spent[k])) or 1, aim=aim, of=len(spent[k])) for k, aim in (("easy", 15), ("medium", 30), ("hard", 45)) if k in spent]
    failing = Counter(t["problem"] for t in tries if not t["passed"])
    byid = {p["id"]: p for p in every}
    hard_topics = Counter()
    for pid, n in failing.items():
        if pid in byid:
            hard_topics[byid[pid]["topic"]] += n
    shown = []
    for t in catalog.topics.values():
        total = sum(p["topic"] == t["id"] for p in every)
        ran = [x for x in tries if x["problem"] in byid and byid[x["problem"]]["topic"] == t["id"]]
        shown.append(dict(id=t["id"], title=t["title"], track=t.get("track", "python"), solved=topics[t["id"]], total=total, passed=percent(sum(x["passed"] for x in ran), len(ran)), runs=len(ran)))
    todo = []

    def add(weight, title, why, button, **place):
        todo.append((weight, dict(title=title, why=why, button=button, place=place)))
    status = {r["id"]: r for r in rows(db, every)}
    due = [r for r in status.values() if r["status"] == "due"]
    if due:
        add(95, "Do your reviews first", f"{len(due)} {'question is' if len(due) == 1 else 'questions are'} due. Repeating just before you forget is the cheapest way to remember.", f"Review {due[0]['title']}", screen="solve", problem=due[0]["id"], review=True)
    label = max(((memory.episodes(db, k), k) for k in CURE), default=(0, ""))
    if label[0] >= 2:
        add(90, f"Beat “{memory.TITLES[label[1]].lower()}”", f"It came up {label[0]} times, more than any other mistake. {CURE[label[1]]}", "Look at your mistakes", screen="journal")
    if len(first) >= 5 and skills[0]["value"] < 50:
        add(80, "Test before you submit", f"{skills[0]['value']}% of your questions pass on the first full run. Learn to find the weak input yourself.", "Play Break the code", screen="train", game="bug")
    weak = [t for t in sorted(shown, key=lambda t: t["passed"] if t["passed"] is not None else 101) if t["runs"] >= 3 and t["passed"] < 50]
    if weak:
        add(78, f"Go back to {weak[0]['title']}", f"{'None' if not weak[0]['passed'] else str(weak[0]['passed']) + '%'} of your full runs passed in this topic. Read the lesson again, then solve two easy ones.", "Open the topic", screen="practice", topic=weak[0]["id"])
    if len(solved) >= 5 and have["alone"] < 70:
        add(74, "Stop at the second hint", f"You solved {have['alone']}% without the last hint or the solution. Give yourself 20 minutes with the first two hints before you open more.", "Pick a question", screen="questions")
    if len(solved) >= 8 and have["medium"] < len(solved) * .35:
        fresh = next((r for r in status.values() if r["difficulty"] == "medium" and r["status"] == "new" and r["asked"] and topics[byid[r["id"]]["topic"]]), None)
        if fresh:
            add(72, "Try more medium questions", f"{have['medium']} of your {len(solved)} solved questions are medium. Interviews ask mostly those.", f"Try {fresh['title']}", screen="solve", problem=fresh["id"], review=False)
    if quiz["n"] >= 5 and skills[2]["value"] < 60:
        add(70, "Practise seeing the method", f"You picked the right method in {skills[2]['value']}% of the quiz. Most of an interview question is decided there.", "Play the quiz", screen="learn", quiz=True)
    if len(solved) >= 10 and held < 3:
        add(68, "Work under time", f"You finished {held} {'test' if held == 1 else 'tests'} so far. Knowing it and doing it with a clock are two skills.", "Open the tests", screen="interview", tests=True)
    # The newest working code of each question, read for loops that a tool would replace.
    newest = {t["problem"]: t["code"] for t in tries if t["passed"] and t["problem"] in byid and not byid[t["problem"]].get("tables")}
    done = {r["problem"] for r in db.execute("SELECT DISTINCT problem FROM training WHERE game='tool' AND won=1")}
    missed = Counter(x["tool"] for code in list(newest.values())[-40:] for x in tools.advice(code) if x["tool"] in pages and x["tool"] not in done)
    if missed:
        tid, n = missed.most_common(1)[0]
        add(66, f"Learn a pro tool: {pages[tid]['title']}", f"{n} of your solutions {'has' if n == 1 else 'have'} a place where a professional would use it.", "Open the lesson", screen="learn", tool=tid)
    unseen = [t for t in shown if not t["runs"] and t["track"] == "python"]
    if len(solved) >= 10 and unseen:
        add(60, f"Open a new topic: {unseen[0]['title']}", f"You have not tried {len(unseen)} of the Python topics yet.", "Open the topic", screen="practice", topic=unseen[0]["id"])
    if len(solved) >= 10 and not any(t["runs"] for t in shown if t["track"] == "sql"):
        add(58, "Start with SQL", "Many interviews have one SQL question, and you have not tried any.", "Open SQL", screen="practice", topic=next(t["id"] for t in shown if t["track"] == "sql"))
    if len(solved) < 10:
        add(50, "Collect ten easy ones", f"You have solved {len(solved)}. With ten solved, this report can say much more about you.", "Pick an easy question", screen="questions")
    days = learn.practised(db)
    ago = lambda d: (date.fromisoformat(review.today()) - date.fromisoformat(d)).days
    week = [dict(solved=sum(v["solved"] for d, v in days.items() if a <= ago(d) < a + 7), days=sum(a <= ago(d) < a + 7 for d in days)) for a in (0, 7)]
    last14 = sum(0 <= (date.fromisoformat(review.today()) - date.fromisoformat(d)).days < 14 for d in days)
    # Somebody who began this week cannot have practised on many days yet.
    if days and last14 < 6 and (date.fromisoformat(review.today()) - date.fromisoformat(min(days))).days >= 10:
        add(55, "Little and often", f"You practised on {last14} of the last 14 days. Twenty minutes on most days beat one long evening.", "Set your daily goal", screen="settings")
    slow = next((t for t in times if t["of"] >= 3 and t["minutes"] > t["aim"]), None)
    if slow:
        add(64, f"Get faster at {slow['level']} questions", f"You need about {slow['minutes']} minutes, and {slow['aim']} is a good aim. Write down your plan in one sentence before you type.", "Take a test", screen="interview", tests=True)
    strong = [t["title"] for t in sorted(shown, key=lambda t: (-(t["passed"] or 0), -t["solved"])) if t["solved"] >= 3 and (t["passed"] or 0) >= 60][:3]
    return dict(level=reached + 1, levels=len(LEVELS), name=LEVELS[reached][0], about=LEVELS[reached][1], sure=len(first) >= 15, runs=len(tries), questions=len(first), strong=strong,
                next=None if after is None else dict(name=after[0], needs=[dict(title=NEEDS[k], have=have[k], need=n) for k, n in after[2].items()]),
                skills=skills, times=times, week=week, topics=[t for t in shown if t["runs"] or t["solved"]], steps=[s for _, s in sorted(todo, key=lambda x: -x[0])][:5], day=review.today(), days=last14)


def add(app, store, catalog, rows):
    @app.get("/api/report")
    def report():
        with store.connect() as db:
            interview.close_old(db)
            return build(db, catalog, app.state.tools, rows)
