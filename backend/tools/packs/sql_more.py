import random
r = random.randint
P = []
def E(**k): P.append(k)


from datetime import date, timedelta


def day(n):
    return (date(2026, 3, 1) + timedelta(days=n)).isoformat()


def table(name, fields, note):
    cols = [[f.rstrip("$"), "TEXT" if f.endswith("$") else "INT"] for f in fields.split()]
    if name in ("Loan", "Crew", "Roster", "Lamp") or "zone$" in fields.split():
        note += " All other columns are non-NULL."
    else:
        note += " All columns are non-NULL."
    return dict(name=name, columns=cols, note=note)


def problem(title, method, level, link, tables, columns, task, sample, why, generate,
            solution, second, mutation, hints, *, extra=(), after=None):
    names = [t["name"] for t in tables]
    def data(parts):
        return dict(zip(names, parts, strict=True))

    def more():
        cases = [data([[] for _ in tables]), *(data(parts) for parts in extra)]
        for n in (1, 3, 10, 17, 28, 43):
            parts = generate(n)
            for rows in parts:
                random.shuffle(rows)
            cases.append(data(parts))
        return cases

    options = {}
    if link:
        if link.startswith("dl/"):
            options["datalemur"] = link[3:]
        else:
            options["leetcode"] = link
    if after:
        options["after"] = after
    columns = columns.split()
    output = ", ".join(f"`{c}`" for c in columns)
    verb = "The checker reads" if after else "Return"
    column_sentence = f"{verb} {output}." if len(columns) == 1 else f"{verb} {output} in that column order."
    E(id=title.lower().replace(" ", "-"), title=title, topic=topic, method=method, level=level,
      tables=tables, columns=columns, statement=f"{task} {column_sentence}",
      solution=solution.strip() + ";", second=second.strip() + ";",
      wrong=[((mutation[0], mutation[1]), mutation[2])], hints=hints.split("|"),
      shown=[data(sample)], whys=[why], more=more, **options)


topic = "sql-joins"
# Problems

boats = table("Boat", "id label$", "Each boat has a unique id. Labels may repeat.")
berths = table("Berth", "boat pier$", "At most one berth per boat.")
boat_rows = [[4, "Kite"], [8, "Kite"], [9, "Fern"]]


def fleet(n):
    return [[[i, random.choice(["Kite", "Fern", "Ash"])] for i in range(n)],
            [[i, random.choice(["East", "West"])] for i in range(n) if r(0, 1)]]


crew = table("Crew", "id lead pay", "Unique id. A lead is another crew member or NULL. Pay is non-NULL.")
team = [[9, None, 40], [3, 9, 55], [1, 9, 40], [2, 9, 20], [4, 9, 31], [5, 9, 38], [7, 3, 55]]


def crews(n):
    return [[[i, None if i == 0 or r(0, 6) == 0 else random.choice([0, r(0, i-1)]),
              r(2, 8)*5] for i in range(n)]]


members = table("Member", "id", "Unique member id.")
loans = table("Loan", "ticket member", "Unique ticket. Anonymous loans have a NULL member.")
loan_sample = [[[1], [2], [3]], [[8, 2], [3, 2], [4, None]]]


def lending(n):
    return [[[i] for i in range(n)], [[i, random.choice([None, r(0, n-1)])] for i in range(n)]]


ware = table("Ware", "id label$", "Unique id. Several wares may share a label.")
sale = table("Sale", "ticket ware units", "Unique ticket. Each sale refers to a listed ware.")


def sales(n):
    return [[[i, random.choice(["Cord", "Hook"])] for i in range(n)],
            [[i, r(0, n-1), r(1, 6)] for i in range(n)]]


gauge = table("Gauge", "day$ depth", "One integer reading per recorded date (YYYY-MM-DD).")
pulses = table("Pulse", "kiln load phase$ tick", "Each (kiln, load) has one open and one close pulse. Ticks are integers.")
grant = table("GrantLog", "member coins", "At most one row per member. Coins is a non-NULL whole number.")
course = table("Course", "id", "Unique course id.")
attempt = table("Attempt", "member course", "Each row records one attempt at a listed course by a listed member. Rows may repeat.")


def drills(n):
    k = min(n, 6)
    return [[[i] for i in range(n)], [[j] for j in range(k)],
            [[r(0, n-1), r(0, k-1)] for _ in range(n)]]


reply = table("Reply", "member status$", "One row per request by a listed member. Status is ok or expired.")


problem("Harbor Roster", "left-join", "easy", "combine-two-tables",
        [boats, berths], "id label pier",
        "A harbor clerk prints one line per boat. Include its label and assigned pier. Leave the pier NULL for a boat waiting for space.",
        [boat_rows, [[4, "East"], [9, "West"]]],
        "Both boats called Kite appear. Only boat 4 has an assigned pier among those two.", fleet,
        """SELECT b.id, b.label, p.pier
FROM Boat b LEFT JOIN Berth p ON p.boat = b.id""",
        """SELECT id, label, (SELECT pier FROM Berth WHERE boat = b.id) AS pier
FROM Boat b""",
        ("LEFT JOIN", "JOIN", "wrong_join"),
        "Which list contains every boat?|Start with the roster and use a left join.|Match on the boat id. An unmatched berth then contributes a NULL pier.")

problem("Higher Deck Pay", "self-join", "easy", "employees-earning-more-than-their-managers",
        [crew], "id",
        "A ferry checks its pay ladder. List the id of each crew member earning strictly more than their immediate lead. Skip crew without a lead.",
        [team[:4]],
        "Member 3 earns 55 and their lead earns 40. Member 1 only ties the lead.", crews,
        """SELECT c.id FROM Crew c
JOIN Crew boss ON boss.id = c.lead
WHERE c.pay > boss.pay""",
        """SELECT id FROM Crew c
WHERE pay > (SELECT pay FROM Crew WHERE id = c.lead)""",
        ("> boss", ">= boss", "off_by_one"),
        "Whose pay belongs beside each member's pay?|Use the crew list in two roles.|Match a member's lead to another member's id. Compare the two pay values on that row.")

problem("Unused Library Cards", "anti-join", "easy", "customers-who-never-order",
        [members, loans], "id",
        "A tool library wants the ids of members who have never borrowed a tool. An anonymous loan counts against nobody.",
        loan_sample,
        "Only member 2 appears on a named ticket.", lending,
        """SELECT m.id FROM Member m
LEFT JOIN Loan l ON l.member = m.id
WHERE l.ticket IS NULL""",
        """SELECT id FROM Member m
WHERE NOT EXISTS (SELECT 1 FROM Loan WHERE member = m.id)""",
        ("l.ticket IS NULL", "l.ticket IS NOT NULL", "wrong_join"),
        "What evidence shows that a card was used?|Look for members with no matching loan.|Start with every card. Keep the cards for which the join supplied no ticket.")

problem("Market Ticket Labels", "inner-join", "easy", "product-sales-analysis-i",
        [ware, sale], "ticket label units",
        "At a rope market, each sale ticket names a ware by id. Print one row per ticket with the ware's label and the number of units on that ticket.",
        [[[4, "Twine"], [2, "Twine"]], [[2, 4, 8], [6, 4, 3]]],
        "The two tickets both refer to ware 4 and keep their own quantities.", sales,
        """SELECT s.ticket, w.label, s.units FROM Sale s
JOIN Ware w ON w.id = s.ware""",
        """SELECT ticket, (SELECT label FROM Ware WHERE id = s.ware) AS label, units
FROM Sale s""",
        ("w.id = s.ware", "w.id = s.ticket", "wrong_join"),
        "Which id identifies the item on a ticket?|Join each sale to the ware catalog.|Use the ware reference to find the label. Keep the ticket and quantity from the sale.")

problem("Deeper Canal Days", "self-join", "easy", "rising-temperature",
        [gauge], "day",
        "A lock keeper measures canal depth. List each recorded date whose depth exceeds the reading exactly one calendar day earlier. Skip dates with no reading the day before.",
        [[[day(0), 5], [day(1), 7], [day(3), 12], [day(4), 12]]],
        "March 2 follows a shallower day. March 4 follows a missing day.", lambda n: [[[day(i), r(-3, 4)] for i in range(n) if i % 5 != 2]],
        """SELECT g.day FROM Gauge g JOIN Gauge prev
ON prev.day = date(g.day, '-1 day')
WHERE g.depth > prev.depth""",
        """WITH readings AS (
 SELECT *, lag(depth) OVER (ORDER BY day) AS prior_depth,
 lag(day) OVER (ORDER BY day) AS prior_day FROM Gauge
) SELECT day FROM readings WHERE date(prior_day, '+1 day') = day AND depth > prior_depth""",
        ("> prev.depth", ">= prev.depth", "off_by_one"),
        "Does the previous reading always come from yesterday?|Match the gauge table to itself by calendar date.|Find yesterday's row for each reading. Compare depths only when that row exists.")

problem("Kiln Turnaround", "self-join", "easy", "average-time-of-process-per-machine",
        [pulses], "kiln mean_ticks",
        "A pottery studio opens and closes each kiln load once. Its duration is the close tick minus the open tick for that load in that kiln. For each kiln with loads, report its mean duration rounded to two decimal places.",
        [[[2, 1, "open", 3], [2, 1, "close", 9], [2, 2, "open", 11], [2, 2, "close", 16], [4, 1, "open", 0], [4, 1, "close", 2]]],
        "Kiln 2 averages durations of 6 and 5 ticks. Kiln 4 takes 2 ticks.", lambda n: [[[i%3, i//3, phase, i*10 + (r(1, 9) if phase=="close" else 0)] for i in range(n) for phase in ("open", "close")]],
        """SELECT a.kiln, round(avg(b.tick - a.tick), 2) AS mean_ticks
FROM Pulse a JOIN Pulse b ON a.kiln = b.kiln AND a.load = b.load
WHERE a.phase = 'open' AND b.phase = 'close' GROUP BY a.kiln""",
        """SELECT kiln, round(1.0 * sum(CASE phase WHEN 'close' THEN tick ELSE -tick END) / count(DISTINCT load), 2) AS mean_ticks
FROM Pulse GROUP BY kiln""",
        ("a.kiln = b.kiln AND ", "", "wrong_join"),
        "Can two kilns reuse a load number?|Pair the two phases with a self join.|Identify a load by both kiln and load number. Average the tick differences within each kiln.")

problem("Small Seed Grants", "left-join", "easy", "employee-bonus",
        [members, grant], "id coins",
        "A seed club reviews members with a grant below 40 coins or no grant at all. Show one row per such member. Show NULL for a missing grant and keep a recorded zero as zero.",
        [[[1], [3], [4], [6]], [[3, 0], [4, 40], [6, 39]]],
        "Member 1 has no grant, member 3 has zero coins, and member 6 is just below the cutoff.", lambda n: [[[i] for i in range(n)], [[i, random.choice([0, 20, 39, 40, 80])] for i in range(n) if r(0, 1)]],
        """SELECT m.id, g.coins FROM Member m LEFT JOIN GrantLog g ON g.member = m.id
WHERE g.coins < 40 OR g.coins IS NULL""",
        """SELECT member AS id, coins FROM GrantLog WHERE coins < 40
UNION ALL SELECT id, NULL FROM Member WHERE id NOT IN (SELECT member FROM GrantLog)""",
        ("LEFT JOIN", "JOIN", "wrong_join"),
        "Who lacks a grant row entirely?|Preserve members with a left join.|Join first, then check the amount. Include the NULL produced by a missing match.")

problem("Practice Card Grid", "left-join", "medium", "students-and-examinations",
        [members, course, attempt], "member course attempts",
        "A climbing club prints a practice grid. For every pair of a listed member and a listed course, count all their attempts, including repeats. Show zero for an untried pair. An empty member or course list gives an empty grid.",
        [[[2], [5]], [[1], [3]], [[2, 1], [2, 1], [5, 3]]],
        "There are four pairs. Member 2 tried course 1 twice and course 3 zero times.", drills,
        """SELECT m.id AS member, c.id AS course, count(a.member) AS attempts
FROM Member m CROSS JOIN Course c
LEFT JOIN Attempt a ON a.member = m.id AND a.course = c.id
GROUP BY m.id, c.id""",
        """SELECT m.id AS member, c.id AS course,
 (SELECT count(*) FROM Attempt WHERE member=m.id AND course=c.id) AS attempts
FROM Member m, Course c""",
        ("count(a.member)", "count(*)", "wrong_group"),
        "Which pairs need a line before you count attempts?|Build the grid with a cross join.|Attach attempts to both keys of the grid. Count a matched column so an untried pair gets zero.")

problem("Wide Watch Teams", "self-join", "medium", "managers-with-at-least-5-direct-reports",
        [crew], "id",
        "A lighthouse service schedules an extra briefing for each lead with at least five immediate crew members. List those leads' ids. Count only people who name the lead directly.",
        [team],
        "Five members name lead 9. Member 7 reports to member 3 and adds nothing to lead 9's count.", crews,
        """SELECT boss.id FROM Crew boss JOIN Crew c ON c.lead = boss.id
GROUP BY boss.id HAVING count(*) >= 5""",
        """SELECT id FROM Crew boss WHERE (SELECT count(*) FROM Crew WHERE lead = boss.id) >= 5""",
        (">= 5", "> 5", "off_by_one"),
        "Who names this lead on their own row?|Group a self join by lead.|Each direct match contributes one person. Keep groups reaching the briefing threshold.",
        extra=[[[[20, None, 30]] + [[i, 20, 25] for i in range(5)] + [[8, 1, 20]]]])

problem("Radio Reply Share", "left-join", "medium", "confirmation-rate",
        [members, reply], "id share",
        "A radio club tracks requests for a signal check. For each listed member, divide their number of replies marked 'ok' by their total requests. Expired requests count in the denominator. Use zero for no requests. Round to two decimal places.",
        [[[1], [2]], [[1, "expired"], [1, "ok"], [1, "expired"]]],
        "Member 1 gets one success in three requests. Member 2 gets zero for having no requests.", lambda n: [[[i] for i in range(n)], [[r(0, n-1), random.choice(["ok", "expired"])] for _ in range(n)]],
        """SELECT m.id, round(avg(CASE WHEN p.status = 'ok' THEN 1.0 ELSE 0 END), 2) AS share
FROM Member m LEFT JOIN Reply p ON p.member = m.id GROUP BY m.id""",
        """SELECT id, coalesce((SELECT round(1.0 * count(*) FILTER (WHERE status='ok') / count(*), 2) FROM Reply WHERE member=m.id), 0) AS share FROM Member m""",
        ("LEFT JOIN", "JOIN", "wrong_join"),
        "How should a member without requests appear?|Average a success flag after a left join.|Give successes a one and expired requests a zero. The unmatched member row also gets zero.")

jobs = table("Shift", "job worker", "Each (job, worker) pair is unique and names a listed worker.")
worker = table("Worker", "id years", "Unique id. Years of experience is a non-NULL integer.")
runs = table("Run", "member route$", "Each row is a trip by a listed member. Routes may repeat.")
visits = table("Visit", "id guest", "Unique visit id. Each visit belongs to one guest.")
stamps = table("Stamp", "visit", "Each stamp belongs to a recorded visit. Several stamps may record the same visit.")
marks = table("Climb", "id wall points", "Unique climb id. Wall and points are non-NULL integers.")
climbs = [[8, 1, 9], [6, 1, 9], [1, 1, 7], [4, 1, 6], [5, 1, 3], [9, 2, 7]]


def scores(n):
    return [[[i, r(1, 4), r(-2, 6)] for i in range(n)]]


line = table("Crate", "slot mass", "Unique positive slot. Mass is a positive integer.")


problem("Workshop Crew Experience", "inner-join", "easy", "project-employees-i",
        [jobs, worker], "job mean_years",
        "For each repair job listed on the shift sheet, find the mean years of experience of its assigned workers. Weight each worker on that job equally, even when several have the same experience. Round to two decimal places.",
        [[[4, 2], [4, 1], [4, 6], [3, 1]], [[1, 3], [2, 3], [6, 8]]],
        "Job 4 averages 3, 3 and 8 years, giving 4.67.", lambda n: [[[i%4, i] for i in range(n)], [[i, r(0, 5)] for i in range(n)]],
        """SELECT s.job, round(avg(w.years), 2) AS mean_years
FROM Shift s JOIN Worker w ON w.id=s.worker GROUP BY s.job""",
        """SELECT job, round(avg((SELECT years FROM Worker WHERE id=s.worker)), 2) AS mean_years FROM Shift s GROUP BY job""",
        ("avg(w.years)", "avg(DISTINCT w.years)", "wrong_duplicates"),
        "Do equal years mean the same worker?|Join the shift sheet to the worker roster.|Find one experience value per assignment. Average those values within each job.")

problem("Direct Crew Payroll", "self-join", "easy", "the-number-of-employees-which-report-to-each-employee",
        [crew], "id reports mean_pay",
        "A ferry reviews its team payroll. For each lead with at least one direct report, give the lead's id, the number of direct reports and their mean pay rounded to the nearest whole unit, with halves rounded up. Exclude the lead's own pay.",
        [team],
        "Member 3 has just one direct report, member 7. Member 9 has five.", crews,
        """SELECT b.id, count(*) AS reports, round(avg(c.pay)) AS mean_pay
FROM Crew b JOIN Crew c ON c.lead=b.id GROUP BY b.id""",
        """SELECT lead AS id, count(*) AS reports, round(1.0*sum(pay)/count(*)) AS mean_pay
FROM Crew WHERE lead IS NOT NULL GROUP BY lead""",
        ("avg(c.pay)", "avg(b.pay)", "misread"),
        "Which side of the match supplies the pay?|Match each lead with their direct reports.|Group matches by the lead's id. Count the reports and average their pay.")

problem("Quarry Route Holdouts", "anti-join", "easy", "sales-person",
        [members, runs], "id",
        "A dispatch office needs the ids of drivers who have never driven the Quarry route. Every member is a driver, including members with no trips.",
        [[[1], [2], [3]], [[1, "Quarry"], [1, "Pier"], [2, "Pier"]]],
        "Driver 1 visited the quarry even though another trip went to the pier.", lambda n: [[[i] for i in range(n)], [[r(0,n-1), random.choice(["Pier","Quarry"])] for _ in range(n)]],
        """SELECT m.id FROM Member m LEFT JOIN Run t ON t.member=m.id AND t.route='Quarry'
WHERE t.member IS NULL""",
        """SELECT id FROM Member EXCEPT SELECT member FROM Run WHERE route='Quarry'""",
        (" AND t.route='Quarry'", "", "misread"),
        "Which trips disqualify a driver?|Anti-join only the quarry trips.|Restrict the matching rows to Quarry. Keep drivers for whom that match fails.")

problem("Rigging Junctions", "self-join", "easy", "tree-node",
        [crew], "id kind",
        "A rigging crew forms a forest. A person with NULL lead is a 'head', even if working alone. Among the rest, a person with any direct reports is a 'branch' and everyone else is a 'tip'. Label every person.",
        [team[:4] + [[12, None, 20], [13, 3, 30]]],
        "Member 12 is a head despite working alone. Member 3 is a branch because member 13 reports to them.", crews,
        """SELECT c.id, CASE WHEN c.lead IS NULL THEN 'head' WHEN count(d.id)>0 THEN 'branch' ELSE 'tip' END AS kind
FROM Crew c LEFT JOIN Crew d ON d.lead=c.id GROUP BY c.id, c.lead""",
        """SELECT id, CASE WHEN lead IS NULL THEN 'head' WHEN EXISTS (SELECT 1 FROM Crew d WHERE d.lead=c.id) THEN 'branch' ELSE 'tip' END AS kind FROM Crew c""",
        ("count(d.id)", "count(*)", "wrong_group"),
        "Which label takes priority?|Use a self join to find children.|Check for a missing lead first. For the others, count matching reports to distinguish branches from tips.")

problem("Dock Tag Ledger", "left-join", "easy", "replace-employee-id-with-the-unique-identifier",
        [boats, berths], "pier label",
        "A dock ledger has one line per boat, showing its pier tag and boat label. Use NULL for a missing pier. Keep repeated output lines when different boats share both displayed values.",
        [boat_rows, [[9, "West"]]],
        "The two boats named Kite each contribute a separate line with a NULL pier.", fleet,
        """SELECT p.pier, b.label FROM Boat b LEFT JOIN Berth p ON p.boat=b.id""",
        """SELECT p.pier, b.label FROM Boat b JOIN Berth p ON p.boat=b.id
UNION ALL SELECT NULL, label FROM Boat WHERE id NOT IN (SELECT boat FROM Berth)""",
        ("SELECT p.pier", "SELECT DISTINCT p.pier", "wrong_duplicates"),
        "Can two ledger lines look identical?|Keep one left-join row per boat.|Attach the pier when it exists. Project the two display columns while preserving repeated rows.")

problem("Unstamped Gate Visits", "left-join", "easy", "customer-who-visited-but-did-not-make-any-transactions",
        [visits, stamps], "guest unstamped",
        "At a fair, a visitor can collect several stamps on one visit. For each guest who made at least one visit without a stamp, count just their unstamped visits.",
        [[[1, 7], [2, 7], [3, 7], [4, 8]], [[1], [1], [4]]],
        "Guest 7 has two unstamped visits. Guest 8 has none and gets no row.", lambda n: [[[i, r(1, 5)] for i in range(n)], [[r(0,n-1)] for _ in range(n)]],
        """SELECT v.guest, count(*) AS unstamped FROM Visit v
LEFT JOIN Stamp s ON v.id=s.visit WHERE s.visit IS NULL GROUP BY v.guest""",
        """SELECT guest, count(*) AS unstamped FROM Visit v
WHERE NOT EXISTS (SELECT 1 FROM Stamp WHERE visit=v.id) GROUP BY guest""",
        ("s.visit IS NULL", "s.visit IS NOT NULL", "missed_null"),
        "Does one stamped visit cover the guest's other visits?|Filter visits with an anti-join before grouping.|Match stamps by visit id. Count the unmatched visits for each guest.")


topic = "sql-windows"


problem("Climb Score Ladder", "row-ranking", "easy", "rank-scores",
        [marks], "id position",
        "Rank every climb across all walls. The highest points get position 1. Equal points share a position and the next distinct score gets the next integer.",
        [climbs],
        "Both scores of 9 are first. The climbs worth 7 points share second place.", scores,
        """SELECT id, dense_rank() OVER (ORDER BY points DESC) AS position FROM Climb""",
        """SELECT id, 1+(SELECT count(DISTINCT points) FROM Climb WHERE points>c.points) AS position FROM Climb c""",
        ("dense_rank()", "rank()", "wrong_duplicates"),
        "What makes the position go up?|Use a dense ranking over scores.|Sort scores from high to low inside the window. Equal scores occupy one level together.")

problem("Wall Record Holders", "top-per-group", "easy", "department-highest-salary",
        [marks], "wall id points",
        "For each climbing wall with a recorded climb, list every climb that matches that wall's highest points. Include all tied record holders.",
        [climbs],
        "Climbs 8 and 6 share wall 1's record. Climb 9 holds wall 2's record.", scores,
        """WITH placed AS (
 SELECT *, rank() OVER (PARTITION BY wall ORDER BY points DESC) AS place FROM Climb
) SELECT wall, id, points FROM placed WHERE place=1""",
        """SELECT wall, id, points FROM Climb c WHERE points=(SELECT max(points) FROM Climb WHERE wall=c.wall)""",
        ("rank()", "row_number()", "wrong_duplicates"),
        "Can a wall have two record holders?|Rank scores within each wall.|Give tied scores the same place. Keep every climb at the first place.")

problem("Podium Chalk Marks", "top-per-group", "medium", "department-top-three-salaries",
        [marks], "wall id points",
        "At each climbing wall, the three highest distinct point values earn chalk marks. List every climb earning a mark, including ties. If a wall has fewer than three distinct values, all its climbs qualify.",
        [climbs],
        "Wall 1 marks scores 9, 7 and 6. Both climbs worth 9 qualify.", scores,
        """WITH placed AS (
 SELECT *, dense_rank() OVER (PARTITION BY wall ORDER BY points DESC) AS place FROM Climb
) SELECT wall, id, points FROM placed WHERE place<=3""",
        """SELECT wall, id, points FROM Climb c WHERE
 (SELECT count(DISTINCT points) FROM Climb WHERE wall=c.wall AND points>c.points)<3""",
        ("dense_rank()", "rank()", "wrong_duplicates"),
        "Does a tied score consume two levels?|Use dense ranks per wall.|Rank the distinct score levels from high to low. Keep all rows in the first three levels.")

problem("Repeating Bell Codes", "neighbour-rows", "medium", "consecutive-numbers",
        [table("Bell", "seq code", "Unique sequence number. Codes are non-NULL integers.")], "code",
        "Read the bell log in increasing sequence number. List each code that occurs in at least three successive log rows. Gaps in sequence numbers do not interrupt a run. Show each qualifying code once.",
        [[[2, 6], [4, 6], [9, 6], [10, 6], [14, 3], [20, 3]]],
        "Four successive rows carry code 6. Code 3 occurs only twice.", lambda n: [[[i*3, r(1, 3)] for i in range(n)]],
        """WITH history AS (
 SELECT code, lag(code) OVER w AS a, lag(code,2) OVER w AS b
 FROM Bell WINDOW w AS (ORDER BY seq)
) SELECT DISTINCT code FROM history WHERE code=a AND code=b""",
        """SELECT DISTINCT code FROM Bell b WHERE
 (SELECT count(*) FROM (SELECT code FROM Bell WHERE seq<=b.seq ORDER BY seq DESC LIMIT 3) t WHERE t.code=b.code)=3""",
        (" AND code=b", "", "off_by_one"),
        "How many earlier rows complete a triple?|Use two offsets into the ordered log.|Compare each code with its two immediate predecessors. Remove duplicate codes after finding the triples.")

takings = table("Tally", "day$ coins", "Dates use YYYY-MM-DD. Each row records one receipt. Several can share a date.")
seats = table("Stool", "seat guest$", "Seats are numbered from 1 through the number of guests with no gaps.")
ledger = table("Entry", "id member day$ units", "Unique entry id. Dates use YYYY-MM-DD. Members can have several entries per day.")
entries = [[6, 1, day(0), 4], [2, 1, day(0), 7], [7, 1, day(2), 2], [9, 1, day(5), 8], [3, 2, day(2), 6]]


def books(n):
    return [[[i, r(1, 4), day(r(0, 12)), r(1, 8)] for i in range(n)]]


target = table("Target", "n", "Zero or one row. When present, n is positive.")
plays = table("Spin", "artist track place", "One chart appearance per row. Place is a positive integer. Each track belongs to one artist.")
annual = table("Harvest", "grove yr kilos", "Each row records a positive weight. A grove may have several rows per year.")
launches = table("Batch", "model month$ units", "One row per model and recorded month. Month is YYYY-MM.")


problem("Last Crate Aboard", "running-totals", "medium", "last-person-to-fit-in-the-bus",
        [line], "slot",
        "Load crates in increasing slot order onto a barge with a mass limit of 25. Stop before the first crate that would exceed the limit. No skipping. Give the slot of the last loaded crate, or no row if none fits.",
        [[[8, 3], [2, 12], [5, 13], [9, 1]]],
        "Slots 2 and 5 total exactly 25. Slot 8 stays ashore.", lambda n: [[[i*2+1, r(1, 32)] for i in range(n)]],
        """WITH load AS (
 SELECT slot, sum(mass) OVER (ORDER BY slot) AS aboard FROM Crate
) SELECT slot FROM load WHERE aboard<=25 ORDER BY slot DESC LIMIT 1""",
        """SELECT c.slot FROM Crate c
WHERE (SELECT sum(mass) FROM Crate WHERE slot<=c.slot)<=25
ORDER BY c.slot DESC LIMIT 1""",
        ("aboard<=25", "aboard<25", "off_by_one"),
        "Does an exact fit overload the barge?|Compute a running total.|Every positive mass increases the load. Take the latest slot whose total still fits.")

problem("Seven Day Till", "running-totals", "medium", "restaurant-growth",
        [takings], "day total daily_mean",
        "A bakery opens on every date from its first receipt through its last, including days without receipts. For each recorded date at least six calendar days after the first receipt, total the coins on that date and the six preceding dates. Divide by seven for the daily mean, rounded to two decimals. Only recorded dates get output rows.",
        [[[day(0), 4], [day(0), 3], [day(6), 7], [day(7), 14]]],
        "March 7 totals 14 across seven dates. On March 8 the March 1 receipts have left the window.", lambda n: [[[day(r(0, n)), r(1, 9)] for _ in range(n)]],
        """WITH daily AS (SELECT day, sum(coins) AS coins FROM Tally GROUP BY day),
 totals AS (SELECT day, min(day) OVER () AS first_day, sum(coins) OVER
 (ORDER BY julianday(day) RANGE BETWEEN 6 PRECEDING AND CURRENT ROW) AS total FROM daily)
SELECT day, total, round(total/7.0,2) AS daily_mean FROM totals WHERE day>=date(first_day,'+6 days')""",
        """SELECT d.day, sum(t.coins) AS total, round(sum(t.coins)/7.0,2) AS daily_mean
FROM (SELECT DISTINCT day FROM Tally) d JOIN Tally t ON t.day BETWEEN date(d.day,'-6 days') AND d.day
WHERE d.day>=date((SELECT min(day) FROM Tally),'+6 days') GROUP BY d.day""",
        ("RANGE BETWEEN", "ROWS BETWEEN", "misread"),
        "Do seven receipt rows always span seven days?|Use a calendar range over daily totals.|Add receipts within six days of each endpoint. Drop endpoints whose window would begin before the bakery opened.")

problem("Paired Counter Stools", "neighbour-rows", "medium", "exchange-seats",
        [seats], "seat guest",
        "At a lunch counter, swap guests between seats 1 and 2, then 3 and 4, and so on. A final unpaired guest stays put. Show the guest now assigned to each seat.",
        [[[1, "Reed"], [2, "Lark"], [3, "Moss"]]],
        "Lark moves to seat 1 and Reed to seat 2. Moss stays at seat 3.", lambda n: [[[i+1, random.choice(["Reed","Lark","Moss"])] for i in range(n)]],
        """SELECT seat, CASE WHEN seat%2=0 THEN lag(guest) OVER w
 ELSE lead(guest,1,guest) OVER w END AS guest FROM Stool WINDOW w AS (ORDER BY seat)""",
        """SELECT CASE WHEN seat%2=0 THEN seat-1 WHEN seat<(SELECT max(seat) FROM Stool) THEN seat+1 ELSE seat END AS seat, guest FROM Stool""",
        ("lead(guest,1,guest)", "lead(guest)", "missed_null"),
        "Where does the last odd seat get its guest?|Read the neighboring guest with a window.|Even seats look backward and odd seats look forward. Supply the current guest when there is no next row.")

problem("Daily Clay Ledger", "running-totals", "medium", "game-play-analysis-iii",
        [ledger], "member day balance",
        "Each studio member deposits clay in whole units. On each date when a member deposits clay, show that member's total deposited units through the end of that date. Produce one row per member and deposit date.",
        [entries],
        "Member 1 deposits 11 units on March 1, then 2 more on March 3 for a balance of 13.", books,
        """WITH daily AS (SELECT member, day, sum(units) AS units FROM Entry GROUP BY member,day)
SELECT member, day, sum(units) OVER (PARTITION BY member ORDER BY day) AS balance FROM daily""",
        """SELECT DISTINCT member, day, (SELECT sum(units) FROM Entry WHERE member=e.member AND day<=e.day) AS balance FROM Entry e""",
        ("PARTITION BY member ", "", "wrong_group"),
        "What is the unit of one output row?|Aggregate daily deposits before the running sum.|Collapse deposits for the same member and date. Accumulate those totals separately for each member.")

problem("Requested Prize Tier", "row-ranking", "medium", "nth-highest-salary",
        [marks, target], "points",
        "A scorer requests the Nth highest distinct point value across all climbs. Read N from `Target.n`, counting the highest value as the first. Return one row with NULL if too few values exist or if no target was supplied.",
        [climbs, [[3]]],
        "The distinct scores start at 9, 7 and 6, so the third tier is 6.", lambda n: [*scores(n), [[r(1, 7)]]],
        """WITH ranked AS (SELECT points, dense_rank() OVER (ORDER BY points DESC) AS tier FROM Climb)
SELECT max(points) AS points FROM ranked WHERE tier=(SELECT n FROM Target)""",
        """SELECT max(c.points) AS points FROM Climb c WHERE
 (SELECT count(DISTINCT points) FROM Climb WHERE points>c.points)=(SELECT n-1 FROM Target)""",
        ("dense_rank()", "rank()", "wrong_duplicates"),
        "Should two equal scores occupy two tiers?|Use dense ranks across all climbs.|Filter to the requested tier. Reduce the matches to one value so an absent tier yields NULL.")

problem("Third Supply Slip", "row-ranking", "medium", "dl/sql-third-transaction",
        [ledger], "member id units",
        "A supply desk files each member's slips by increasing date, breaking same-day ties by smaller entry id first. Show the id and units of exactly the third slip for each member who has at least three slips.",
        [entries],
        "Member 1's slips are 2, 6, 7 and 9 in filing order. Slip 7 is third.", books,
        """WITH filed AS (SELECT *, row_number() OVER (PARTITION BY member ORDER BY day,id) AS pos FROM Entry)
SELECT member,id,units FROM filed WHERE pos=3""",
        """SELECT member,id,units FROM Entry e WHERE (SELECT count(*) FROM Entry p WHERE p.member=e.member AND (p.day,p.id)<(e.day,e.id))=2""",
        ("ORDER BY day,id", "ORDER BY id", "wrong_order"),
        "Which slips precede a same-day slip?|Number slips within each member's file.|Sort by date and then id. Keep the slip numbered three in each partition.")

problem("Three Day Press Pace", "running-totals", "medium", "dl/rolling-average-tweets",
        [ledger], "member day mean_units",
        "Each `member` identifies a printer. For each printer and each date it printed, average its daily totals over the three calendar days ending on that date. Exclude dates with no entries from the denominator. Round to two decimal places.",
        [entries],
        "For member 1 on March 3, the recorded daily totals in range are 11 and 2. Their mean is 6.5.", books,
        """WITH daily AS (SELECT member, day, sum(units) AS total FROM Entry GROUP BY member,day)
SELECT member, day, round(avg(total) OVER (PARTITION BY member ORDER BY julianday(day)
 RANGE BETWEEN 2 PRECEDING AND CURRENT ROW),2) AS mean_units FROM daily""",
        """SELECT e.member,e.day,round(1.0*sum(p.units)/count(DISTINCT p.day),2) AS mean_units
FROM (SELECT DISTINCT member,day FROM Entry) e JOIN Entry p ON p.member=e.member AND p.day BETWEEN date(e.day,'-2 days') AND e.day GROUP BY e.member,e.day""",
        ("RANGE BETWEEN", "ROWS BETWEEN", "off_by_one"),
        "Does the third latest print date always lie inside three days?|Use a date range on daily totals.|First collect each printer's work by date. Average only daily rows within two days of the current date.")

problem("Chart Shelf Leaders", "row-ranking", "medium", "dl/top-fans-rank",
        [plays], "artist place",
        "A record shop counts chart appearances in positions 1 through 10 inclusive. Every qualifying row counts, even for a repeat track. Rank artists with any qualifying rows by decreasing count, with ties sharing a rank and no rank skipped. Show artists at ranks 1 through 5.",
        [[[2, 20, 10], [2, 20, 1], [3, 30, 2], [4, 40, 11]]],
        "Artist 2 has two qualifying appearances. Artist 4 has none.", lambda n: [[[a, a*10+r(0,2), r(1,12)] for a in [r(1,9) for _ in range(n)]]],
        """WITH hits AS (SELECT artist,count(*) AS hits FROM Spin WHERE place<=10 GROUP BY artist),
 ranked AS (SELECT artist,dense_rank() OVER (ORDER BY hits DESC) AS place FROM hits)
SELECT artist,place FROM ranked WHERE place<=5""",
        """WITH totals AS (SELECT artist,count(*) AS n FROM Spin WHERE place BETWEEN 1 AND 10 GROUP BY artist),
 positions AS (SELECT a.artist,1+count(DISTINCT b.n) AS place FROM totals a LEFT JOIN totals b ON b.n>a.n GROUP BY a.artist) SELECT artist,place FROM positions WHERE place<=5""",
        ("place<=10", "place<10", "off_by_one"),
        "Does a repeat track still earn its artist a point?|Count appearances before ranking artists.|Discard positions outside the cutoff. Rank the grouped counts densely and keep the first five levels.",
        extra=[[[[artist, artist*10, 10] for artist, hits in enumerate([7, 7, 6, 5, 4, 3, 3, 2, 1]) for _ in range(hits)]]])

problem("Orchard Growth Book", "neighbour-rows", "medium", "dl/yoy-growth-rate",
        [annual], "grove yr growth_pct",
        "For each grove and harvest year in the log, compare that year's total kilos with the same grove's total in the immediately preceding calendar year. Report the percentage change relative to the preceding total, rounded to two decimals. Use NULL when that year is missing.",
        [[[1, 2022, 4], [1, 2022, 2], [1, 2023, 5], [1, 2025, 7]]],
        "The change from 6 to 5 kilos is -16.67 percent. The missing 2024 harvest leaves 2025 without a comparison.", lambda n: [[[r(1,3),r(2020,2026),r(1,8)] for _ in range(n)]],
        """WITH yearly AS (SELECT grove,yr,sum(kilos) AS kg FROM Harvest GROUP BY grove,yr),
 prior AS (SELECT *,lag(yr) OVER w AS last_yr,lag(kg) OVER w AS prev FROM yearly WINDOW w AS (PARTITION BY grove ORDER BY yr))
SELECT grove,yr,CASE WHEN last_yr=yr-1 THEN round(100.0*(kg-prev)/prev,2) END AS growth_pct FROM prior""",
        """WITH y AS (SELECT grove,yr,sum(kilos) AS kg FROM Harvest GROUP BY grove,yr)
SELECT a.grove,a.yr,round(100.0*(a.kg-b.kg)/b.kg,2) AS growth_pct FROM y a LEFT JOIN y b ON a.grove=b.grove AND b.yr=a.yr-1""",
        ("last_yr=yr-1", "prev IS NOT NULL", "misread"),
        "Is the previous recorded year always last year?|Inspect the previous year and its total with lag.|Aggregate harvests before comparing them. Use the earlier total only if the years are adjacent.")

problem("Alternating Scale Pans", "row-ranking", "medium", "dl/odd-even-measurements",
        [ledger], "day odd_units even_units",
        "A scale alternates pans each date. Number that date's entries across all members from 1 in increasing id order. For each recorded date, sum the units from odd positions and from even positions separately. Use zero for a pan with no entries.",
        [entries],
        "On March 1, entry 2 puts 7 units on the odd pan and entry 6 puts 4 on the even pan.", books,
        """WITH numbered AS (SELECT *,row_number() OVER (PARTITION BY day ORDER BY id) AS pos FROM Entry)
SELECT day,sum(CASE WHEN pos%2=1 THEN units ELSE 0 END) AS odd_units,
 sum(CASE WHEN pos%2=0 THEN units ELSE 0 END) AS even_units FROM numbered GROUP BY day""",
        """WITH labels AS (SELECT e.*, (SELECT count(*) FROM Entry WHERE day=e.day AND id<=e.id)%2 AS odd FROM Entry e)
SELECT day,sum(units*odd) AS odd_units,sum(units*(1-odd)) AS even_units FROM labels GROUP BY day""",
        ("PARTITION BY day ", "", "wrong_group"),
        "When does the first pan get used again?|Restart row numbering each day.|Use the entry id to determine position. Split the daily sum by the parity of that position.")


problem("First Month Dispatch", "top-per-group", "easy", "dl/card-launch-success",
        [launches], "model month units",
        "For each pump model in the dispatch book, show the month and units from its earliest recorded month. Compare months as calendar months, including the year.",
        [[[2,"2025-12",4], [2,"2026-01",9], [4,"2026-02",6]]],
        "Model 2 first appears in December 2025, before its larger January dispatch.", lambda n: [[[i%4,day(i*31)[:7],r(0,9)] for i in range(n)]],
        """WITH ordered AS (SELECT *,row_number() OVER (PARTITION BY model ORDER BY month) AS pos FROM Batch)
SELECT model,month,units FROM ordered WHERE pos=1""",
        """SELECT model,month,units FROM Batch b WHERE NOT EXISTS (SELECT 1 FROM Batch WHERE model=b.model AND month<b.month)""",
        ("ORDER BY month", "ORDER BY month DESC", "wrong_order"),
        "Which field tells you when a model launched?|Rank months within each model.|Start with the earliest month. Read the units from that same row.")

def bench_log(n):
    size = min(n, 3)
    return [[[i] for i in range(size)],
            [[i, r(1, 4), r(0, size - 1)] for i in range(n)]]


problem("Full Bench Badges", "running-totals", "medium", "dl/supercloud-customer",
        [table("Bench", "id", "One row per bench, with unique id."),
         table("Tryout", "seq member bench", "Unique sequence number. Every tryout uses a listed bench.")],
        "member seq",
        "A workshop awards a badge on the first tryout at which a member has used every listed bench. Read tryouts in increasing sequence number. Show each badge earner and the sequence number when they earned it. Repeat visits add no credit. With no benches or no completed sets, return no rows.",
        [[[1], [3]], [[2, 7, 1], [3, 7, 1], [6, 8, 3], [9, 7, 3], [10, 7, 3]]],
        "Member 7 repeats bench 1 before reaching bench 3 at tryout 9. Member 8 never tries bench 1.",
        bench_log,
        """WITH first_visits AS (
    SELECT member, bench, min(seq) AS seq
    FROM Tryout
    GROUP BY member, bench
), progress AS (
    SELECT member, seq, count(*) OVER (PARTITION BY member ORDER BY seq) AS covered
    FROM first_visits
)
SELECT member, seq FROM progress
WHERE covered = (SELECT count(*) FROM Bench)""",
        """SELECT t.member, min(t.seq) AS seq FROM Tryout t
WHERE NOT EXISTS (
    SELECT 1 FROM Bench b
    WHERE NOT EXISTS (
        SELECT 1 FROM Tryout p
        WHERE p.member=t.member AND p.bench=b.id AND p.seq<=t.seq
    )
)
GROUP BY t.member""",
        ("min(seq)", "max(seq)", "wrong_order"),
        "Which visit first earns credit for a particular bench?|Keep first visits and count them cumulatively.|Within each member's history, each new bench increases coverage by one. Select the event where coverage reaches the catalog size.",
        extra=[[[[4], [5]], [[1, 2, 5], [4, 2, 4], [8, 2, 4], [12, 2, 5]]]])

topic = "sql-subqueries"
posts = table("Posting", "worker yard main$", "Unique (worker, yard). A worker with several yards has exactly one Y flag. Other flags are N.")
votes = table("Vote", "judge poster stars day$", "Each row is one vote. Stars are integers from 1 to 5. Dates use YYYY-MM-DD.")
policies = table("Plot", "id old new x y", "Unique id. Both values and both coordinates are non-NULL integers.")
ties = table("Tie", "a b", "One undirected tie per pair. No self ties. Endpoints may appear in either order.")
boxes = table("Part", "parent child qty", "Positive units per edge. Unique parent-child pair. The finite parts graph has no directed cycles.")


problem("Runner Up Bid", "scalar-subquery", "easy", "second-highest-salary",
        [table("Bid", "id lot points", "Unique bid id. Points are non-NULL integers.")], "points",
        "At a climbing club auction, members bid points on equipment. Each row of `Bid` records one offer. Find the second highest distinct bid across all lots. Return exactly one row, with NULL if there are fewer than two distinct bids.",
        [climbs],
        "Two bids of 9 share the top level. The next lower bid is 7.", scores,
        """SELECT max(points) AS points FROM Bid WHERE points < (SELECT max(points) FROM Bid)""",
        """SELECT (SELECT DISTINCT points FROM Bid ORDER BY points DESC LIMIT 1 OFFSET 1) AS points""",
        ("points <", "points <=", "off_by_one"),
        "Which bids remain after dropping the top value?|Use the highest bid as a scalar cutoff.|Keep bids strictly below the maximum. The maximum of the remaining bids gives the runner-up.")

problem("Home Repair Yard", "exists-check", "easy", "primary-department-for-each-employee",
        [posts], "worker yard",
        "Choose one home yard for each worker on the posting sheet. A worker with a single posting uses that yard regardless of its flag. A worker with several postings uses the one marked Y.",
        [[[3,1,"N"],[8,1,"N"],[8,2,"Y"],[4,3,"Y"]]],
        "Worker 3 has one yard and needs no Y flag. Worker 8 uses yard 2.", lambda n: [[[i,j,"Y" if j==home and (k>1 or i%2) else "N"] for i in range(n) for k in [r(1,3)] for home in [r(0,k-1)] for j in range(k)]],
        """SELECT worker,yard FROM Posting p WHERE main='Y' OR NOT EXISTS
 (SELECT 1 FROM Posting WHERE worker=p.worker AND yard<>p.yard)""",
        """SELECT worker,coalesce(max(yard) FILTER (WHERE main='Y'),min(yard)) AS yard FROM Posting GROUP BY worker""",
        ("main='Y' OR NOT EXISTS", "main='Y' AND NOT EXISTS", "misread"),
        "When can an unmarked posting be home?|Check for another yard with an existence test.|Accept a marked posting immediately. Also accept a posting if its worker has no other yard.")

problem("Poster Fair Picks", "named-steps", "medium", "movie-rating",
        [votes], "award winner",
        "Give two awards at a poster fair. The 'judge' award goes to the judge who cast the most votes over all dates. The 'poster' award goes to the poster with the highest mean stars among March 2026 votes only. Break each tie by smaller numeric id. Give one row per award with an eligible winner. Omit an award with no votes in its period.",
        [[[3,8,5,day(0)],[1,4,5,day(1)],[1,8,1,day(-1)],[3,4,2,day(31)]]],
        "The judges tie at two votes, so judge 1 wins. The March means tie at five stars, so poster 4 wins.", lambda n: [[[r(1,4),r(1,5),r(1,5),day(r(-8,38))] for _ in range(n)]],
        """WITH j AS (SELECT judge FROM Vote GROUP BY judge ORDER BY count(*) DESC,judge LIMIT 1),
 p AS (SELECT poster FROM Vote WHERE day>='2026-03-01' AND day<'2026-04-01' GROUP BY poster ORDER BY avg(stars) DESC,poster LIMIT 1)
SELECT 'judge' AS award,judge AS winner FROM j UNION ALL SELECT 'poster',poster FROM p""",
        """WITH candidates AS (SELECT 'judge' AS award,judge AS winner,count(*) AS score FROM Vote GROUP BY judge
 UNION ALL SELECT 'poster',poster,avg(stars) FROM Vote WHERE substr(day,1,7)='2026-03' GROUP BY poster),
 ranked AS (SELECT *,row_number() OVER (PARTITION BY award ORDER BY score DESC,winner) AS pos FROM candidates) SELECT award,winner FROM ranked WHERE pos=1""",
        ("DESC,poster", "DESC,poster DESC", "wrong_order"),
        "Do both awards use the same dates?|Compute the two winners in separate named steps.|Apply each award's own date rule and scoring rule. Sort tied candidates by id before taking one winner.",
        extra=[[[[8, 2, 4, day(2)], [3, 6, 5, day(4)], [9, 6, 3, day(5)]]]])

problem("Shared Appraisals", "exists-check", "medium", "investments-in-2016",
        [policies], "total",
        "Surveyors give each plot an old and a new appraisal. Add the new appraisals of plots whose old appraisal occurs on another plot and whose exact coordinate pair occurs only once. Return one row with zero if no plot qualifies.",
        [[[1,4,8,0,1],[2,4,6,0,2],[3,7,5,0,2],[4,7,9,1,1]]],
        "Plots 1 and 4 share old values with other plots and have unique locations. Their new values add to 17.", lambda n: [[[i,r(1,6),r(1,10),r(0,4),r(0,4)] for i in range(n)]],
        """SELECT coalesce(sum(p.new),0) AS total FROM Plot p
WHERE EXISTS (SELECT 1 FROM Plot q WHERE q.id<>p.id AND q.old=p.old)
 AND NOT EXISTS (SELECT 1 FROM Plot q WHERE q.id<>p.id AND q.x=p.x AND q.y=p.y)""",
        """WITH marked AS (SELECT new,count(*) OVER (PARTITION BY old) AS matches,count(*) OVER (PARTITION BY x,y) AS sites FROM Plot)
SELECT coalesce(sum(new),0) AS total FROM marked WHERE matches>1 AND sites=1""",
        (" AND q.y=p.y", "", "wrong_group"),
        "Which comparisons need another plot?|Use separate existence checks for value and location.|Look for a matching old appraisal. Reject the plot if another row matches both coordinates.")

problem("Busiest Patch Cords", "named-steps", "medium", "friend-requests-ii-who-has-the-most-friends",
        [ties], "socket cords",
        "Each patch cord joins two distinct sockets. Count cords touching each socket and list all sockets tied for the largest count. An empty rack gives no rows.",
        [[[5, 8], [8, 2], [5, 2], [2, 9], [9, 5]]],
        "Sockets 2 and 5 each touch three cords. The other sockets touch two.", lambda n: [random.sample([[i,j] for i in range(11) for j in range(i)],n)],
        """WITH ends AS (SELECT a AS socket FROM Tie UNION ALL SELECT b FROM Tie),
 counts AS (SELECT socket,count(*) AS cords FROM ends GROUP BY socket)
SELECT socket,cords FROM counts WHERE cords=(SELECT max(cords) FROM counts)""",
        """WITH sockets AS (SELECT a AS s FROM Tie UNION SELECT b FROM Tie),
 ranked AS (SELECT s,count(*) AS cords,rank() OVER (ORDER BY count(*) DESC) AS pos FROM sockets JOIN Tie ON s IN (a,b) GROUP BY s)
SELECT s AS socket,cords FROM ranked WHERE pos=1""",
        ("UNION ALL", "UNION", "wrong_duplicates"),
        "Can a socket appear at either end of a cord?|Combine both endpoint columns before counting.|Keep every endpoint occurrence when combining the columns. Compare each socket count with the largest count.")

problem("All Sample Drawers", "exists-check", "medium", "customers-who-bought-all-products",
        [members, table("Drawer", "id", "Unique drawer id."),
         table("Checkout", "member drawer", "One checkout per row. Both ids refer to listed rows.")], "id",
        "A museum logs each time a member checks out a sample drawer. List members who have checked out every listed drawer at least once. If the drawer catalog is empty, list every member, even one with no checkouts.",
        [[[2],[3],[5]],[[1],[4]],[[2,1],[2,1],[3,1],[3,4]]],
        "Member 2 tried drawer 1 twice but missed drawer 4. Only member 3 qualifies.", lambda n: drills(n) if n!=3 else [[[1],[2],[3]],[],[]],
        """SELECT id FROM Member m
WHERE NOT EXISTS (
    SELECT 1 FROM Drawer d
    WHERE NOT EXISTS (
        SELECT 1 FROM Checkout a WHERE a.member=m.id AND a.drawer=d.id
    )
)""",
        """SELECT m.id FROM Member m LEFT JOIN Checkout a ON a.member=m.id GROUP BY m.id
HAVING count(DISTINCT a.drawer)=(SELECT count(*) FROM Drawer)""",
        ("a.member=m.id AND ", "", "wrong_group"),
        "What single drawer could rule a member out?|Use nested existence checks for missing coverage.|Search the catalog for a drawer the member never tried. Keep the member only if that search finds nothing.")

problem("Broken Lead References", "exists-check", "easy", "employees-whose-manager-left-the-company",
        [table("Roster","id lead pay","Unique id. Lead is NULL or an id that may be absent.")], "id",
        "A yard keeps a partial staff roster. List workers earning less than 40 whose recorded lead id is missing from the roster. A NULL lead means no lead was assigned and does not qualify.",
        [[[2,7,30],[3,None,25],[4,2,10],[8,7,40]]],
        "Worker 2 names missing lead 7 and earns below 40. Worker 8 is exactly at the cutoff.", lambda n: [[[i,random.choice([None,r(0,n+3)]),r(1,6)*10] for i in range(n)]],
        """SELECT id FROM Roster w WHERE pay<40 AND lead IS NOT NULL
AND NOT EXISTS (SELECT 1 FROM Roster WHERE id=w.lead)""",
        """SELECT w.id FROM Roster w LEFT JOIN Roster b ON b.id=w.lead
WHERE w.pay<40 AND w.lead IS NOT NULL AND b.id IS NULL""",
        (" AND lead IS NOT NULL", "", "missed_null"),
        "Is a missing person the same as a blank lead field?|Check a non-NULL reference with an anti-subquery.|Start with workers below the pay cutoff who name a lead. Test whether that id still has a roster row.")

topic = "sql-analytics"
gate = table("Gate", "day$ crowd", "Unique date in YYYY-MM-DD format. Crowd is a nonnegative integer.")
parcel = table("Parcel", "id guest filed$ wanted$", "Unique id. Dates use YYYY-MM-DD. Wanted is on or after filed.")
bank = table("Drawer", "id zone$ day$ state$ coins", "Unique id. Zone may be NULL. State is paid or held. Coins is nonnegative.")
rides = table("Lift", "id rider pilot day$ status$", "Each ride names a listed rider and pilot. Unique id. Status is done or stopped.")
badge = table("Badge", "id blocked", "Unique id. Blocked is 0 or 1.")
prices = table("Price", "ware day$ coins", "At most one change per ware and date. Dates use YYYY-MM-DD.")


problem("Second Day Clay Club", "retention", "medium", "game-play-analysis-iv",
        [ledger], "share",
        "For each member in the clay ledger, take their first recorded date. Find the fraction of these members with any entry exactly one calendar day later. Count each member once. Return one row, rounded to two decimals, using zero for an empty ledger.",
        [[[1,4,day(0),2],[2,4,day(1),2],[3,4,day(1),6],[4,8,day(1),3],[5,8,day(3),4]]],
        "Member 4 returns the next day and member 8 returns later. The share is 0.5.", books,
        """WITH starts AS (SELECT member,min(day) AS first_day FROM Entry GROUP BY member)
SELECT coalesce(round(avg(EXISTS (SELECT 1 FROM Entry e WHERE e.member=s.member AND e.day=date(s.first_day,'+1 day'))),2),0) AS share FROM starts s""",
        """WITH daily AS (SELECT DISTINCT member,day FROM Entry),
 seq AS (SELECT *,row_number() OVER w AS pos,lead(day) OVER w AS next_day FROM daily WINDOW w AS (PARTITION BY member ORDER BY day))
SELECT coalesce(round(avg(coalesce(next_day=date(day,'+1 day'),0)),2),0) AS share FROM seq WHERE pos=1""",
        ("e.day=date(s.first_day,'+1 day')", "e.day>s.first_day", "misread"),
        "How many votes should each member get?|Track next-day retention from each member's first date.|Make one row per member. Average a flag for the existence of an entry on the required date.")

problem("Busy Ferry Streaks", "gaps-and-islands", "hard", "human-traffic-of-stadium",
        [gate], "day crowd",
        "List each ferry date belonging to a run of at least three consecutive calendar dates with crowd at least 40 on every date. A missing date or smaller crowd breaks a run. Show each qualifying date once with its own crowd.",
        [[[day(i),v] for i,v in [(0,40),(1,45),(2,51),(3,48),(5,60),(6,55),(7,39)]]],
        "The first four dates form a qualifying run. The next stretch ends after two busy dates.", lambda n: [[[day(i),random.choice([30,40,50,60])] for i in range(n) if i%9!=4]],
        """WITH busy AS (SELECT *,julianday(day)-row_number() OVER (ORDER BY day) AS island FROM Gate WHERE crowd>=40),
 sized AS (SELECT *,count(*) OVER (PARTITION BY island) AS length FROM busy)
SELECT day,crowd FROM sized WHERE length>=3""",
        """SELECT g.day,g.crowd FROM Gate g WHERE EXISTS (SELECT 1 FROM Gate a JOIN Gate b ON b.day=date(a.day,'+1 day') JOIN Gate c ON c.day=date(a.day,'+2 days')
 WHERE min(a.crowd,b.crowd,c.crowd)>=40 AND g.day BETWEEN a.day AND c.day)""",
        ("crowd>=40", "crowd>40", "off_by_one"),
        "Which dates should you remove before looking for runs?|Group consecutive busy dates into islands.|Subtract the ordered row number from each busy date's day number. The difference stays constant across adjacent dates.")

problem("March Bench Traffic", "funnel-and-share", "easy", "user-activity-for-the-past-30-days-i",
        [ledger], "day members",
        "A workshop reviews the 30 calendar dates ending March 30, 2026, inclusive. For each date in that period with at least one entry, count the distinct members who used the bench that date. Omit idle dates.",
        [[[i,1 if i<4 else 2,day(d),3] for i,d in enumerate([-1,0,0,29,29,30])]],
        "March 1 has one member despite two entries. March 30 has two members. March 31 falls outside the period.", lambda n: [[[i,r(1,5),day(r(-3,33)),r(1,8)] for i in range(n)]],
        """SELECT day,count(DISTINCT member) AS members FROM Entry
WHERE day BETWEEN '2026-03-01' AND '2026-03-30' GROUP BY day""",
        """WITH visits AS (SELECT DISTINCT member,day FROM Entry WHERE day>='2026-03-01' AND day<'2026-03-31')
SELECT day,count(*) AS members FROM visits GROUP BY day""",
        ("count(DISTINCT member)", "count(member)", "wrong_duplicates"),
        "Can one member leave more than one entry a day?|Count unique members within the date range.|Filter the dates before grouping. Deduplicate the members separately within each date.")

problem("First Parcel Rush", "funnel-and-share", "medium", "immediate-food-delivery-ii",
        [parcel], "rush_pct",
        "For each guest with a parcel, examine only their earliest filing date. If several parcels were filed that day, use the smallest id. A parcel is urgent when its wanted date equals its filing date. Report the percentage of guests whose selected parcel is urgent. Round to two decimals and return one row with zero for no guests.",
        [[[5,1,day(0),day(0)],[2,1,day(0),day(2)],[4,2,day(1),day(1)]]],
        "Guest 1's first parcel by the tie rule is 2. Only guest 2's selected parcel is urgent.", lambda n: [[[i,r(1,5),day(d),day(d+r(0,2))] for i in range(n) for d in [r(0,5)]]],
        """WITH filed AS (SELECT *,row_number() OVER (PARTITION BY guest ORDER BY filed,id) AS pos FROM Parcel)
SELECT coalesce(round(100.0*avg(wanted=filed),2),0) AS rush_pct FROM filed WHERE pos=1""",
        """SELECT coalesce(round(100.0*sum(wanted=filed)/count(*),2),0) AS rush_pct FROM Parcel p WHERE NOT EXISTS
 (SELECT 1 FROM Parcel q WHERE q.guest=p.guest AND (q.filed,q.id)<(p.filed,p.id))""",
        ("filed,id", "filed,id DESC", "wrong_order"),
        "Which parcel represents a guest with two first-day filings?|Rank filings within each guest's history.|Select the first parcel using both date and id. Compute the urgent percentage over those selected parcels.")

problem("Monthly Drawer Audit", "conditional-counting", "medium", "monthly-transactions-i",
        [bank], "month zone tickets paid_tickets coins paid_coins",
        "For every recorded calendar month and zone, count all drawer tickets and paid tickets, then total their coins both overall and for paid tickets alone. Format month as YYYY-MM. Group unknown zones together under NULL within each month. Use zero for paid counts and sums when all tickets are held.",
        [[[1,None,day(0),"held",5],[2,None,day(1),"held",6],[3,"East",day(-1),"paid",2],[4,"East",day(2),"paid",4]]],
        "The unknown zone in March has two tickets worth 11 coins, all held. February and March have separate East rows.", lambda n: [[[i,random.choice([None,"East","West"]),day(r(-40,40)),random.choice(["held","paid"]),r(0,12)] for i in range(n)]],
        """SELECT substr(day,1,7) AS month,zone,count(*) AS tickets,sum(state='paid') AS paid_tickets,
 sum(coins) AS coins,sum(CASE WHEN state='paid' THEN coins ELSE 0 END) AS paid_coins FROM Drawer GROUP BY month,zone""",
        """WITH totals AS (SELECT strftime('%Y-%m',day) AS m,zone,state,count(*) AS n,sum(coins) AS amount FROM Drawer GROUP BY m,zone,state)
SELECT m AS month,zone,sum(n) AS tickets,coalesce(max(n) FILTER (WHERE state='paid'),0) AS paid_tickets,sum(amount) AS coins,coalesce(max(amount) FILTER (WHERE state='paid'),0) AS paid_coins FROM totals GROUP BY m,zone""",
        ("count(*) AS tickets", "count(zone) AS tickets", "missed_null"),
        "Which totals must include held tickets?|Use conditional aggregation for the paid columns.|Group by both month and zone. Add a paid amount only when the ticket is paid.")

problem("Lift Dispatch Losses", "funnel-and-share", "hard", "trips-and-users",
        [badge, rides], "day stopped_share",
        "A lift dispatch desk reviews March 1 through March 3, 2026, inclusive. A ride counts only if neither its rider nor its pilot is blocked. For each date with eligible rides, give the fraction of those rides marked stopped, rounded to two decimal places. Omit dates with none.",
        [[[1,0],[2,1],[3,0]], [[1,1,3,day(0),"done"],[2,1,2,day(0),"stopped"],[3,3,1,day(0),"stopped"],[4,2,1,day(2),"done"]]],
        "Two March 1 rides qualify and one stopped. March 3 has only a blocked rider.", lambda n: [[[i,int(i%4==1)] for i in range(n)], [[i,r(0,n-1),r(0,n-1),day(r(-1,4)),random.choice(["done","stopped"])] for i in range(n)]],
        """SELECT l.day,round(avg(l.status='stopped'),2) AS stopped_share FROM Lift l
JOIN Badge r ON r.id=l.rider JOIN Badge p ON p.id=l.pilot
WHERE r.blocked=0 AND p.blocked=0 AND l.day BETWEEN '2026-03-01' AND '2026-03-03' GROUP BY l.day""",
        """WITH allowed AS (SELECT id FROM Badge WHERE blocked=0)
SELECT day,round(1.0*count(*) FILTER (WHERE status='stopped')/count(*),2) AS stopped_share FROM Lift
WHERE rider IN allowed AND pilot IN allowed AND day>='2026-03-01' AND day<'2026-03-04' GROUP BY day""",
        (" AND p.blocked=0", "", "wrong_join"),
        "Can a ride qualify when only the rider is cleared?|Check both participants before computing a daily share.|Match each badge in its own role. Group eligible rides by date and average their stopped flags.")

problem("Winter Rack Pivot", "pivot", "easy", "reformat-department-table",
        [launches], "model jan feb mar",
        "Print one winter dispatch line for every pump model in the book, even if it appears only outside the season. Show its units in January, February and March of 2026 in separate columns. Use NULL for an unrecorded month and preserve a recorded zero.",
        [[[2,"2025-01",9],[3,"2026-01",0],[3,"2026-03",7],[4,"2026-02",5]]],
        "Model 2 has three NULL cells. Model 3 has a recorded zero in January and no February value.", lambda n: [[[i%4,day((i-4)*31)[:7],r(0,8)] for i in range(n)]],
        """SELECT model,max(CASE WHEN month='2026-01' THEN units END) AS jan,
 max(CASE WHEN month='2026-02' THEN units END) AS feb,
 max(CASE WHEN month='2026-03' THEN units END) AS mar FROM Batch GROUP BY model""",
        """SELECT DISTINCT model,(SELECT units FROM Batch WHERE model=b.model AND month='2026-01') AS jan,
 (SELECT units FROM Batch WHERE model=b.model AND month='2026-02') AS feb,
 (SELECT units FROM Batch WHERE model=b.model AND month='2026-03') AS mar FROM Batch b""",
        ("THEN units END", "THEN units ELSE 0 END", "missed_null"),
        "What should a missing month's cell contain?|Pivot the month with conditional aggregation.|Group all records by model. Populate each cell from its one matching month.")

problem("Market Price Snapshot", "top-per-group", "medium", "product-price-at-a-given-date",
        [prices], "ware coins",
        "A stall starts every ware at 10 coins. A dated change sets its price starting that day until the next change. Show the closing price on March 5, 2026, for each ware appearing anywhere in the price log, even one whose first change comes later.",
        [[[1,day(0),18],[1,day(4),7],[1,day(6),20],[2,day(5),8]]],
        "Ware 1 changes to 7 on March 5 itself. Ware 2 still costs 10 on that date.", lambda n: [[[i%5,day(i//5-2),r(1,20)] for i in range(n)]],
        """WITH spans AS (SELECT *,lead(day) OVER (PARTITION BY ware ORDER BY day) AS until_day FROM Price)
SELECT w.ware,coalesce(s.coins,10) AS coins FROM (SELECT DISTINCT ware FROM Price) w LEFT JOIN spans s
 ON s.ware=w.ware AND s.day<='2026-03-05' AND (s.until_day>'2026-03-05' OR s.until_day IS NULL)""",
        """SELECT DISTINCT ware,coalesce((SELECT coins FROM Price WHERE ware=p.ware AND day<='2026-03-05' ORDER BY day DESC LIMIT 1),10) AS coins FROM Price p""",
        ("s.day<=", "s.day<", "off_by_one"),
        "When does a price stop applying?|Turn changes into validity intervals.|Use each next change as the end of the current price. Match the snapshot date to its interval, using the initial price if none covers it.")

contacts = table("Contact", "id address$", "Unique id. Address is non-NULL text with case-sensitive equality.")
flags = table("Lamp", "id side$", "Unique id. Side is L, R or NULL.")
signup = table("Signup", "id", "Unique signup id.")
checks = table("CheckLog", "signup result$", "One check per row for a listed signup. Result is pass or retry.")


problem("Crew Pay Bands", "pivot", "easy", "count-salary-categories",
        [crew], "band workers",
        "A payroll sheet always shows three bands. Label pay below 30 'low', pay from 30 through 50 inclusive 'mid', and pay above 50 'high'. Count workers in each band. Include all three rows even for an empty crew.",
        [[[1,None,30],[2,1,50],[3,1,51]]],
        "Both endpoints fall in mid. High has one worker and low has zero.", crews,
        """WITH bands(band) AS (VALUES ('low'),('mid'),('high')),
 labeled AS (SELECT id,CASE WHEN pay<30 THEN 'low' WHEN pay<=50 THEN 'mid' ELSE 'high' END AS band FROM Crew)
SELECT b.band,count(l.id) AS workers FROM bands b LEFT JOIN labeled l ON l.band=b.band GROUP BY b.band""",
        """SELECT 'low' AS band,count(*) AS workers FROM Crew WHERE pay<30 UNION ALL
SELECT 'mid',count(*) FROM Crew WHERE pay BETWEEN 30 AND 50 UNION ALL SELECT 'high',count(*) FROM Crew WHERE pay>50""",
        ("pay<30", "pay<=30", "off_by_one"),
        "Where do rows for empty bands come from?|Start with a fixed list of bands.|Label each worker by pay. Attach the workers to the band list and count matched ids.")

problem("Prune Mailing Cards", "change-rows", "easy", "delete-duplicate-emails",
        [contacts], "id address",
        "Delete duplicate mailing cards from `Contact`. Among rows with exactly the same address, keep only the smallest id. Compare the entire text case-sensitively. The result is the remaining table, with one row per address.",
        [[[9,"bay@pier"],[3,"bay@pier"],[1,"Bay@pier"],[5,"elm@pier"]]],
        "Card 3 survives instead of card 9. Card 1 has a capital B, so it also stays.", lambda n: [[[i,random.choice(["Bay@pier","bay@pier","elm@pier","fir@pier"])] for i in range(n)]],
        """DELETE FROM Contact AS c WHERE EXISTS
 (SELECT 1 FROM Contact earlier WHERE earlier.address=c.address AND earlier.id<c.id)""",
        """DELETE FROM Contact WHERE id NOT IN (SELECT min(id) FROM Contact GROUP BY address)""",
        ("earlier.id<c.id", "earlier.id>c.id", "wrong_order"),
        "Which other card proves a card can go?|Delete rows with a smaller-id match.|Compare both the address and the id. A card without an earlier match survives.", after="SELECT id,address FROM Contact")

problem("Reverse Lamp Sides", "change-rows", "easy", "swap-sex-of-employees",
        [flags], "id side",
        "A stage crew reverses its lamp plan. Update `Lamp` so that every 'L' becomes 'R' and every 'R' becomes 'L'. A NULL side stays NULL. Keep every lamp id. The result is the updated table.",
        [[[8,"L"],[2,"R"],[4,None]]],
        "Lamp 8 switches to R, lamp 2 to L, and lamp 4 still has no side.", lambda n: [[[i,random.choice(["L","R",None])] for i in range(n)]],
        """UPDATE Lamp SET side=CASE side WHEN 'L' THEN 'R' WHEN 'R' THEN 'L' ELSE side END""",
        """WITH reverse_side(old,new) AS (VALUES ('L','R'), ('R','L'))
UPDATE Lamp SET side=(SELECT new FROM reverse_side WHERE old=Lamp.side)""",
        ("ELSE side", "ELSE 'L'", "missed_null"),
        "Which original value determines the new side?|Map both sides in one update.|Assign the opposite side for each known letter. Preserve the unknown side.", after="SELECT id,side FROM Lamp")

problem("Returning Bench Members", "retention", "medium", "dl/active-user-retention",
        [ledger], "returning_members",
        "Count distinct members with at least one workshop entry in February 2026 and at least one in March 2026. Extra entries in either month add nothing. Return one row with zero if nobody qualifies.",
        [[[1,2,day(-1),1],[2,2,day(0),4],[3,2,day(2),3],[4,5,day(0),2],[5,5,day(31),6]]],
        "Member 2 uses the bench in both target months. Member 5 appears in March and April only.", lambda n: [[[i,r(1,8),day(r(-45,45)),r(1,5)] for i in range(n)]],
        """SELECT count(*) AS returning_members FROM (
 SELECT member FROM Entry WHERE day>='2026-02-01' AND day<'2026-03-01' INTERSECT
 SELECT member FROM Entry WHERE day>='2026-03-01' AND day<'2026-04-01'
)""",
        """SELECT count(*) AS returning_members FROM (SELECT member FROM Entry WHERE substr(day,1,7) IN ('2026-02','2026-03') GROUP BY member HAVING count(DISTINCT substr(day,1,7))=2)""",
        (" INTERSECT", " UNION", "wrong_structure"),
        "Which members belong to both monthly sets?|Take the intersection of two monthly cohorts.|Build a member set for each calendar month. Count the ids shared by both sets.")

problem("Slip Count Histogram", "named-steps", "easy", "dl/histogram-tweets",
        [ledger], "slips members",
        "Make a histogram of supply-desk use in March 2026. Count each member's March slips (one per entry). For each positive slip count that occurs, show how many members have exactly that count. No March slips means no output rows.",
        [[[1,2,day(0),7],[2,2,day(0),3],[3,5,day(3),1],[4,6,day(6),2],[5,6,day(-1),3]]],
        "Members 5 and 6 each filed one March slip. Member 2 filed two.", lambda n: [[[i,r(1,6),day(r(-8,36)),r(1,4)] for i in range(n)]],
        """WITH tallies AS (SELECT member,count(*) AS slips FROM Entry
 WHERE day>='2026-03-01' AND day<'2026-04-01' GROUP BY member)
SELECT slips,count(*) AS members FROM tallies GROUP BY slips""",
        """WITH tagged AS (SELECT DISTINCT member,count(*) OVER (PARTITION BY member) AS slips FROM Entry WHERE substr(day,1,7)='2026-03')
SELECT DISTINCT slips,count(*) OVER (PARTITION BY slips) AS members FROM tagged""",
        ("count(*) AS slips", "count(DISTINCT day) AS slips", "wrong_duplicates"),
        "Is a histogram row about a member or a frequency?|Aggregate twice at different levels.|Count slips per member within March. Then count members sharing each positive total.")

problem("Cleared Signup Share", "funnel-and-share", "easy", "dl/signup-confirmation-rate",
        [signup, checks], "share",
        "For a workshop signup drive, a signup clears if any of its checks has result 'pass'. Divide the number of cleared signups by all signups, including those never checked. Return one row rounded to two decimals. Use zero if there are no signups.",
        [[[1],[2],[3]],[[1,"retry"],[1,"pass"],[1,"pass"],[2,"retry"]]],
        "Only signup 1 clears. Its repeated pass counts once, giving a share of 0.33.", lambda n: [[[i] for i in range(n)], [[r(0,n-1),random.choice(["retry","pass"])] for _ in range(n)]],
        """WITH cleared AS (SELECT DISTINCT signup FROM CheckLog WHERE result='pass')
SELECT coalesce(round(1.0*count(c.signup)/count(*),2),0) AS share FROM Signup s LEFT JOIN cleared c ON c.signup=s.id""",
        """SELECT coalesce(round(avg(EXISTS (SELECT 1 FROM CheckLog WHERE signup=s.id AND result='pass')),2),0) AS share FROM Signup s""",
        ("SELECT DISTINCT signup", "SELECT signup", "wrong_duplicates"),
        "Can a second pass clear the same signup twice?|Reduce successful checks to a set of signup ids.|Match that set to the full signup list. Divide the number of matches by the list size.")
