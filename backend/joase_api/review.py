from datetime import date, timedelta

LEVELS = ["easy","medium","hard"]


def today():
    return date.today().isoformat()


def interval(level):
    return (1,3,7,14,30)[max(0,min(level,4))]


def status(row, tried, day):
    if row["due"] and row["due"] <= day and row["revealed"] != day:
        return "due"
    if row["solved"]:
        return "solved"
    return "tried" if tried or row["help"] else "new"


def after_submit(db, p, passed, day):
    pid = p["problem"]
    due_now = bool(p["due"] and p["due"] <= day)
    level, due = p["level"], p["due"]
    # The solution was opened during this review, so it proves nothing yet.
    peeked = due_now and p["revealed"] == day
    solved = bool(p["solved"] or (passed and (not p["revealed"] or p["revealed"] < day)))
    if not passed and due:
        level = max(0,level-1)
    elif passed and due_now and not peeked:
        level = min(4,level+1)
    failures = db.execute("SELECT COUNT(*) FROM attempts WHERE problem=? AND mode='submit' AND passed=0",(pid,)).fetchone()[0]
    if (passed and ((not due and (p["help"] or p["pointer_used"] or failures > 1)) or due_now)) or (not passed and due):
        due = (date.fromisoformat(day) + timedelta(days=1 if peeked and passed else interval(level))).isoformat()
    db.execute("UPDATE progress SET solved=?,level=?,due=? WHERE problem=?",(solved,level,due,pid))
    return bool(passed and solved and due_now and not peeked)

