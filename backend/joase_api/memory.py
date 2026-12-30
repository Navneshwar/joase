from datetime import date
import json
import math

TITLES = dict(off_by_one="Off by one", missed_empty="Missed empty or single input",
              wrong_start="Wrong starting value", wrong_loop="Wrong loop condition",
              pointer_not_moved="Pointer not moved", changed_while_looping="Changed a list while looping",
              wrong_structure="Wrong data structure", too_slow="Too slow", misread="Misread the problem",
              wrong_return="Wrong return value", python_slip="Python slip", sql_slip="SQL slip",
              missed_null="Forgot about NULL", wrong_join="Wrong join", wrong_group="Wrong grouping",
              wrong_duplicates="Duplicates kept or lost", wrong_order="Wrong order or ties", other="Other")

# These can only happen in a query. The others in this list can happen in both languages.
SQL_ONLY = {"sql_slip","missed_null","wrong_join","wrong_group","wrong_duplicates","wrong_order"}
BOTH = {"misread","too_slow","wrong_return"}


def langs(label):
    return ["python","sql"] if label in BOTH else ["sql"] if label in SQL_ONLY else ["python"]


def sign(result):
    """How a run failed. The same sign as a known wrong answer means very likely the same mistake."""
    f = result["failure"]
    return f and [result["tests_passed"], f["kind"], f["input"], f["actual"], result.get("digest")]


def known(problem, mode, result):
    mine = sign(result)
    same = [(problem["wrong"][name], signs[mode]) for name, signs in problem.get("signs", {}).items() if signs[mode] and signs[mode][:4] == mine[:4]]
    # Failing every test in the same way beats failing the first one in the same way.
    exact = {label for label, theirs in same if theirs[4] and theirs[4] == mine[4]}
    found = exact or {label for label, _ in same}
    return found.pop() if len(found) == 1 else None


def huge(value):
    return any(map(huge, value)) if isinstance(value, list) else type(value) is int and abs(value) > 10**6


def rule(f, small_only):
    if f["kind"] == "timeout":
        # Five seconds on a tiny input is an endless loop, not a slow method.
        return "too_slow" if len(json.dumps(f["input"])) > 400 or huge(f["input"]) else "pointer_not_moved"
    if f["error"].startswith("IndexError") and (small_only or "pop from empty" in f["error"]):
        return "missed_empty"
    if "changed size during iteration" in f["error"]:
        return "changed_while_looping"
    if f["error"].startswith("IndexError"):
        return "off_by_one"
    if f["error"].startswith(("OperationalError", "ProgrammingError", "IntegrityError", "DatabaseError")):
        return "sql_slip"
    if f["kind"] == "error":
        return "python_slip"
    if small_only and f["kind"] == "wrong_answer":
        return "missed_empty"
    if f["kind"] == "wrong_answer" and f["actual"] is None and f["expected"] is not None:
        return "wrong_return"
    if isinstance(f["actual"], list) and isinstance(f["expected"], list) and f["actual"] and f["actual"] in (f["expected"][1:], f["expected"][:-1]):
        return "off_by_one"
    return None


def episodes(db,label):
    return db.execute("SELECT COUNT(*) FROM (SELECT DISTINCT problem,day FROM attempts WHERE label=?)",
                      (label,)).fetchone()[0]


def similarity(a,b):
    if not a or not b or len(a)!=len(b):
        return 0
    norm = math.hypot(*a)*math.hypot(*b)
    return sum(x*y for x,y in zip(a,b))/norm if norm else 0


def matches(db, entry):
    if entry["label"] in (None,"other"):
        return []
    vector = json.loads(entry["vector"] or "null")
    found = []
    seen = set()
    for r in db.execute("SELECT * FROM attempts WHERE problem!=? AND label IS NOT NULL AND label!='other' ORDER BY id DESC",(entry["problem"],)):
        episode = (r["problem"],r["label"],r["day"])
        exact = entry["label"] == r["label"]
        near = exact and entry["topic"] == r["topic"]
        score = similarity(vector,json.loads(r["vector"] or "null"))
        if episode not in seen and (exact or score >= .8):
            seen.add(episode)
            count = episodes(db,r["label"])
            found.append((near, exact, r["day"], count, score, r["id"],
                          dict(id=r["id"],day=r["day"],title=r["title"],label=r["label"],count=count)))
    return [v[-1] for v in sorted(found,reverse=True)[:3]]


def reminder(entry):
    if entry is None:
        return None
    day = date.fromisoformat(entry["day"])
    times = "once so far" if entry["count"] == 1 else f"{entry['count']} times now"
    return (f"In {entry['title']} on {day.day} {day:%B} your mistake was "
            f"“{TITLES[entry['label']].lower()}”. You have made it {times}.")


def clean_since(db, catalog, tag):
    """The questions solved well since this mistake last happened: whether it ever did, which ones, whether the last attempt added one,
    and the questions where it happened that are not solved again yet. Solving one of these starts the count anew."""
    seen, pending = [], []
    recorded = fresh = False
    for r in db.execute("SELECT problem,label,qualified FROM attempts ORDER BY id"):
        fresh = False
        problem = r["problem"]
        # The mistake counts wherever it happens. Only questions that can cause it count as proof against it.
        if r["label"] == tag:
            recorded = True
            pending += [problem] if problem not in pending else []
            seen.clear()
        elif tag not in catalog.problems.get(problem,{}).get("mistakes",[]):
            continue
        elif r["qualified"]:
            if problem in pending:
                pending.remove(problem)
                seen.clear()
            elif problem not in seen:
                seen.append(problem)
                fresh = True
    return recorded, seen, fresh, pending


def beaten(db, catalog, pid):
    earned = []
    for tag in catalog.problems[pid]["mistakes"]:
        recorded, seen, fresh, _ = clean_since(db,catalog,tag)
        if recorded and fresh and len(seen) == 5:
            earned.append(tag)
    return earned
