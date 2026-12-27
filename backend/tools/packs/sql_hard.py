"""Hard SQL questions that interviews really use."""
import random
from datetime import date, timedelta

r, pick = random.randint, random.choice
P = []


def day(n, start=date(2026, 3, 1)):
    return (start + timedelta(n)).isoformat()


def some(n, values):
    return random.sample(values, min(n, len(values)))


def T(name, columns, note=""):
    return dict(name=name, columns=[[c.split(":")[0], "TEXT" if c.endswith(":t") else "INT"] for c in columns.split()], **(dict(note=note) if note else {}))


def E(title, method, slug, tables, columns, statement, shown, why, more, solution, second, wrong, hints, **k):
    topic = {"row-ranking": "sql-windows", "running-totals": "sql-windows", "neighbour-rows": "sql-windows", "top-per-group": "sql-windows", "gaps-and-islands": "sql-analytics", "retention": "sql-analytics", "funnel-and-share": "sql-analytics",
             "pivot": "sql-analytics", "recursive-query": "sql-subqueries", "named-steps": "sql-subqueries", "exists-check": "sql-subqueries", "self-join": "sql-joins", "left-join": "sql-joins", "anti-join": "sql-joins", "date-work": "sql-dates-text"}[method]
    names = [t["name"] for t in tables]
    P.append(dict(id=title.lower().replace(" ", "-").replace("'", ""), title=title, topic=topic, method=method, level=k.pop("level", "hard"), leetcode=slug, tables=tables, columns=columns.split(), statement=statement,
                  solution=solution.strip(), second=second.strip(), wrong=wrong, hints=hints.split("|"), shown=[dict(zip(names, s)) for s in shown], whys=why.split("|"),
                  more=lambda: [dict(zip(names, [[] for _ in names]))] + [dict(zip(names, more(n))) for n in (1, 2, 3, 5, 8, 14, 25, 40)], **k))


E("Middle Bean", "running-totals", "find-median-given-frequency-of-numbers", [T("Jar", "size amount", "`size` is unique and `amount` is at least 1.")], "median",
  "A sorted row of beans was packed into jars: a jar says how many beans of one `size` there are. Return the median size of all beans as `median`, rounded to one decimal. With an even number of beans, the median is the average of the two in the middle. Without any jar, return one row with NULL.",
  [[[[4, 3], [7, 1], [9, 2]]], [[[1, 2], [5, 1]]]], "The beans are 4, 4, 4, 7, 9, 9. The two in the middle are 4 and 7.|The beans are 1, 1, 5.",
  lambda n: [[[s, r(1, 6)] for s in some(n, range(-20, 60))]], """
WITH running AS (
    SELECT size, amount,
           SUM(amount) OVER (ORDER BY size) AS upto,
           SUM(amount) OVER () AS total
    FROM Jar
)
-- A middle bean lies in every jar that touches the half of all beans.
SELECT ROUND(AVG(size), 1) AS median
FROM running
WHERE upto * 2 >= total AND (upto - amount) * 2 <= total
""", """
WITH RECURSIVE bean(size, left) AS (
    SELECT size, amount FROM Jar UNION ALL SELECT size, left - 1 FROM bean WHERE left > 1
), placed AS (SELECT size, ROW_NUMBER() OVER (ORDER BY size) AS n, COUNT(*) OVER () AS total FROM bean)
SELECT ROUND(AVG(size), 1) AS median FROM placed WHERE n IN ((total + 1) / 2, (total + 2) / 2)""",
  [((" * 2 <= total", " * 2 < total"), "off_by_one")],
  "How many beans lie before a jar, and how many up to its end?|Add up the amounts in the order of the sizes.|Compare the running total with the total of all beans. A jar holds a middle bean if its end reaches at least the half and its start is not beyond the half. Average the sizes of those jars.")

E("Fair Stall Pay", "named-steps", "average-salary-departments-vs-company", [T("Worker", "id stall:t", "`id` is unique."), T("Pay", "worker day:t amount", "Every `worker` exists in `Worker`.")], "month stall comparison",
  "For each month and each stall with a payment in that month, compare the average payment of the stall with the average payment of the whole market in the same month. Return `month` like `2026-03`, the `stall`, and `comparison`: `higher`, `lower` or `same`.",
  [[[[1, 'Soup'], [2, 'Soup'], [3, 'Wool']], [[1, '2026-06-30', 50], [2, '2026-06-30', 30], [3, '2026-06-30', 55], [2, '2026-05-31', 45], [3, '2026-05-31', 45]]]],
  "In June the market average is 45. Soup has 40, Wool has 55. In May all averages are 45.",
  lambda n: [[[i, pick(["Tea", "Cloth", "Fish"])] for i in range(1, n + 1)], [[r(1, n), pick(["2026-01-31", "2026-02-28", "2026-03-31"]), 10 * r(1, 9)] for _ in range(n * 2)]], """
WITH averages AS (
    SELECT SUBSTR(p.day, 1, 7) AS month, w.stall,
           AVG(p.amount) OVER (PARTITION BY SUBSTR(p.day, 1, 7), w.stall) AS own,
           AVG(p.amount) OVER (PARTITION BY SUBSTR(p.day, 1, 7)) AS market
    FROM Pay AS p
    JOIN Worker AS w ON w.id = p.worker
)
SELECT DISTINCT month, stall,
       CASE WHEN own > market THEN 'higher' WHEN own < market THEN 'lower' ELSE 'same' END AS comparison
FROM averages
""", """
SELECT s.month, s.stall, CASE WHEN s.a = m.a THEN 'same' WHEN s.a > m.a THEN 'higher' ELSE 'lower' END AS comparison
FROM (SELECT SUBSTR(day, 1, 7) AS month, stall, AVG(amount) AS a FROM Pay JOIN Worker ON id = worker GROUP BY 1, 2) AS s
JOIN (SELECT SUBSTR(day, 1, 7) AS month, AVG(amount) AS a FROM Pay GROUP BY 1) AS m ON m.month = s.month""",
  [(("OVER (PARTITION BY SUBSTR(p.day, 1, 7)) AS market", "OVER () AS market"), "wrong_group")],
  "Which two averages stand side by side in one row of the answer?|Work out the average twice: per month and stall, and per month.|Window functions put both averages beside every payment. Then compare them, and keep each pair of month and stall once.")

E("Camp Name Board", "pivot", "students-report-by-geography", [T("Guest", "name:t camp:t", "`camp` is `East`, `North` or `West`. No name appears twice in the same camp.")], "east north west",
  "Write the guests on a board with three columns `east`, `north` and `west`. Each column lists the names of its camp in alphabetical order from the top. The first row holds the first name of each camp, the second row the second names, and so on. Fill short columns with NULL.",
  [[[["Mia", "East"], ["Bo", "West"], ["Ann", "East"], ["Zed", "North"]]]], "Ann and Mia fill the column `east`. The other columns have one name each.",
  lambda n: [[list(x) for x in some(n, [(a, c) for a in ("Ann", "Bo", "Cy", "Di", "Ed", "Flo", "Gus", "Hal", "Ida", "Jo", "Kim", "Lu", "Mo", "Ned") for c in ("East", "North", "West")])]], """
WITH placed AS (
    SELECT name, camp, ROW_NUMBER() OVER (PARTITION BY camp ORDER BY name) AS place
    FROM Guest
)
SELECT MAX(CASE WHEN camp = 'East' THEN name END) AS east,
       MAX(CASE WHEN camp = 'North' THEN name END) AS north,
       MAX(CASE WHEN camp = 'West' THEN name END) AS west
FROM placed
GROUP BY place
""", """
WITH p AS (SELECT name, camp, (SELECT COUNT(*) FROM Guest AS o WHERE o.camp = g.camp AND o.name <= g.name) AS n FROM Guest AS g)
SELECT e.name AS east, o.name AS north, w.name AS west
FROM (SELECT DISTINCT n FROM p) AS a
LEFT JOIN p AS e ON e.n = a.n AND e.camp = 'East' LEFT JOIN p AS o ON o.n = a.n AND o.camp = 'North' LEFT JOIN p AS w ON w.n = a.n AND w.camp = 'West'""",
  [(("PARTITION BY camp ORDER BY name", "ORDER BY name"), "wrong_group")],
  "What do the names in one row of the board have in common?|Give every guest a place inside of the own camp.|Number the names of each camp alphabetically. Group by that number, and pick the name of each camp with a `CASE` inside of `MAX`.")

E("Second Day Guests", "retention", "game-play-analysis-v", [T("Visit", "member day:t games", "A member has at most one row per day.")], "start_day members share",
  "The start day of a member is the day of the first visit. For each start day, return `start_day`, the number of `members` who started then, and the `share` of them who came back on the very next day, rounded to two decimals.",
  [[[[4, '2026-05-10', 2], [4, '2026-05-11', 3], [6, '2026-05-10', 1], [6, '2026-05-12', 4], [7, '2026-05-12', 0], [7, '2026-05-13', 1]]]], "Members 4 and 6 started on May 10, and only member 4 came back the next day.",
  lambda n: [[[m, day(d), r(0, 9)] for m, d in some(n * 2, [(m, d) for m in range(1, n // 2 + 2) for d in range(28, 28 + 6)])]], """
WITH starts AS (
    SELECT member, MIN(day) AS start_day
    FROM Visit
    GROUP BY member
)
SELECT s.start_day, COUNT(*) AS members, ROUND(1.0 * COUNT(v.member) / COUNT(*), 2) AS share
FROM starts AS s
LEFT JOIN Visit AS v ON v.member = s.member AND v.day = DATE(s.start_day, '+1 day')
GROUP BY s.start_day
""", """
WITH seen AS (SELECT member, day, ROW_NUMBER() OVER (PARTITION BY member ORDER BY day) AS n, LEAD(day) OVER (PARTITION BY member ORDER BY day) AS later FROM Visit)
SELECT day AS start_day, COUNT(*) AS members, ROUND(AVG(CASE WHEN JULIANDAY(later) - JULIANDAY(day) = 1 THEN 1.0 ELSE 0.0 END), 2) AS share
FROM seen WHERE n = 1 GROUP BY day""",
  [(("LEFT JOIN", "JOIN"), "wrong_join")],
  "Who belongs to the group of a start day?|Find the first day of each member, then look for a visit one day later.|Join each start with the visit of the next day, and keep members without one. The matched rows divided by all rows of the start day give the share.")

E("App or Counter", "left-join", "user-purchase-platform", [T("Spending", "member day:t place:t amount", "`place` is `app` or `counter`. A member has at most one row per day and place.")], "day place total members",
  "On each day, a customer buys in the `app`, at the `counter`, or in `both` places. For every day in the table, return three rows with `day`, `place` (`app`, `counter`, `both`), the `total` amount spent by the customers of that kind, and their number as `members`. Use 0 if there are none.",
  [[[[1, "2026-03-01", "app", 40], [1, "2026-03-01", "counter", 60], [2, "2026-03-01", "app", 25]]]], "Member 1 counts as `both` with 100. Nobody bought only at the counter.",
  lambda n: [[[m, day(d), p, 5 * r(1, 9)] for m, d, p in some(n, [(m, d, p) for m in range(1, 9) for d in range(4) for p in ("app", "counter")])]], """
WITH kind AS (
    SELECT member, day, SUM(amount) AS amount,
           CASE WHEN COUNT(*) = 2 THEN 'both' ELSE MIN(place) END AS place
    FROM Spending
    GROUP BY member, day
), board AS (
    SELECT DISTINCT day, p.place
    FROM Spending
    CROSS JOIN (SELECT 'app' AS place UNION SELECT 'counter' UNION SELECT 'both') AS p
)
SELECT b.day, b.place, COALESCE(SUM(k.amount), 0) AS total, COUNT(k.member) AS members
FROM board AS b
LEFT JOIN kind AS k ON k.day = b.day AND k.place = b.place
GROUP BY b.day, b.place
""", """
WITH m AS (SELECT day, member, SUM(CASE WHEN place = 'app' THEN amount END) AS a, SUM(CASE WHEN place = 'counter' THEN amount END) AS c FROM Spending GROUP BY day, member)
SELECT day, 'app' AS place, SUM(CASE WHEN c IS NULL THEN a ELSE 0 END) AS total, SUM(c IS NULL) AS members FROM m GROUP BY day
UNION ALL SELECT day, 'counter', SUM(CASE WHEN a IS NULL THEN c ELSE 0 END), SUM(a IS NULL) FROM m GROUP BY day
UNION ALL SELECT day, 'both', SUM(CASE WHEN a + c IS NOT NULL THEN a + c ELSE 0 END), SUM(a + c IS NOT NULL) FROM m GROUP BY day""",
  [(("LEFT JOIN kind", "JOIN kind"), "wrong_join"), (("CASE WHEN COUNT(*) = 2 THEN 'both' ELSE MIN(place) END", "MIN(place)"), "misread")],
  "Which rows must appear even if nobody fits?|First decide for each member and day which of the three kinds it is.|Build a list with every day and all three kinds. Attach the members of each kind with a `LEFT JOIN`, then add up amounts and count.")

E("Second Sale Favourite", "row-ranking", "market-analysis-ii", [T("Seller", "id favourite:t", "`id` is unique."), T("Item", "id brand:t", "`id` is unique."), T("Sale", "day:t item seller", "A seller sells at most one item per day.")], "seller matches",
  "Return for every seller the id as `seller`, and in `matches` the text `yes` if the second item they sold, by day, is of their `favourite` brand. Otherwise write `no`, also for sellers with fewer than two sales. Every item that was sold is in the Item table.",
  [[[[1, "Oak"], [2, "Elm"], [3, "Oak"]], [[10, "Oak"], [11, "Elm"]], [["2026-03-02", 10, 1], ["2026-03-01", 11, 1], ["2026-03-01", 11, 2], ["2026-03-05", 10, 2]]]], "Seller 1 sold the Oak item second. The second sale of seller 2 is not Elm, and seller 3 sold nothing.",
  lambda n: [[[i, pick(["Oak", "Elm"])] for i in range(1, n + 1)], [[i, pick(["Oak", "Elm"])] for i in range(10, 14)], [[day(d), r(10, 13), s] for s, d in some(n * 2, [(s, d) for s in range(1, n + 1) for d in range(4)])]], """
WITH numbered AS (
    SELECT seller, item, ROW_NUMBER() OVER (PARTITION BY seller ORDER BY day) AS place
    FROM Sale
)
SELECT s.id AS seller, CASE WHEN i.brand = s.favourite THEN 'yes' ELSE 'no' END AS matches
FROM Seller AS s
LEFT JOIN numbered AS n ON n.seller = s.id AND n.place = 2
LEFT JOIN Item AS i ON i.id = n.item
""", """
SELECT s.id AS seller, CASE WHEN EXISTS (
    SELECT 1 FROM Sale AS x JOIN Item AS i ON i.id = x.item WHERE x.seller = s.id AND i.brand = s.favourite
    AND (SELECT COUNT(*) FROM Sale AS e WHERE e.seller = s.id AND e.day < x.day) = 1) THEN 'yes' ELSE 'no' END AS matches FROM Seller AS s""",
  [(("n.place = 2", "n.place = 1"), "off_by_one"), (("LEFT JOIN numbered AS n ON n.seller = s.id AND n.place = 2\nLEFT JOIN Item", "JOIN numbered AS n ON n.seller = s.id AND n.place = 2\nJOIN Item"), "wrong_join")],
  "What happens to a seller with one sale only?|Number the sales of each seller by day.|Attach only the sale with number 2 to every seller, and then its item. Compare the brand. Sellers without a second sale stay in the list and get `no`.")

E("Group Champions", "top-per-group", "tournament-winners", [T("Player", "id team", "`id` is unique."), T("Match", "first second first_points second_points", "`first` and `second` are players of the same team group.")], "team player",
  "Players are split into groups called `team`. A player's score is the sum of all points from their matches, as `first` or as `second`. Players without a match have 0. Return for each `team` the `player` with the highest score. If several share it, take the smallest id.",
  [[[[1, 1], [2, 1], [3, 2], [4, 2]], [[1, 2, 3, 0], [2, 1, 4, 1], [4, 3, 2, 2]]]], "Players 1 and 2 both have 4 points, and so do 3 and 4 with 2 points. The smaller id wins.",
  lambda n: [[[i, i % 3 + 1] for i in range(1, n + 1)], [[a, b, r(0, 3), r(0, 3)] for a, b in some(n * 2, [(a, b) for a in range(1, n + 1) for b in range(1, n + 1) if a != b and a % 3 == b % 3])]], """
WITH scored AS (
    SELECT first AS player, first_points AS points FROM Match
    UNION ALL
    SELECT second, second_points FROM Match
), ranked AS (
    SELECT p.team, p.id AS player,
           ROW_NUMBER() OVER (PARTITION BY p.team ORDER BY COALESCE(SUM(s.points), 0) DESC, p.id) AS place
    FROM Player AS p
    LEFT JOIN scored AS s ON s.player = p.id
    GROUP BY p.team, p.id
)
SELECT team, player
FROM ranked
WHERE place = 1
""", """
WITH t AS (SELECT id, team, COALESCE((SELECT SUM(first_points) FROM Match WHERE first = id), 0) + COALESCE((SELECT SUM(second_points) FROM Match WHERE second = id), 0) AS s FROM Player)
SELECT team, id AS player FROM t AS a WHERE NOT EXISTS (SELECT 1 FROM t AS b WHERE b.team = a.team AND (b.s > a.s OR (b.s = a.s AND b.id < a.id)))""",
  [(("UNION ALL", "UNION"), "wrong_duplicates"), (("DESC, p.id)", "DESC, p.id DESC)"), "wrong_order")],
  "In how many columns can the points of one player stand?|Bring both sides of every match into one column.|Stack the two halves of `Match` with `UNION ALL` and add up the points per player. Then number the players of each group by score, and by id for ties.")

E("Purchases per Visit", "recursive-query", "number-of-transactions-per-visit", [T("Visit", "member day:t", "Each pair is unique."), T("Purchase", "member day:t amount", "A purchase happens only on a day on which the member visited.")], "purchases visits",
  "Count how many visits had 0 purchases, how many had 1, and so on. Return a row for every number from 0 up to the largest number of purchases in one visit, with `purchases` and the number of `visits`. Numbers in between that never happened get 0. Without any visit, return the single row 0 and 0.",
  [[[[1, "2026-03-01"], [2, "2026-03-01"], [3, "2026-03-02"]], [[1, "2026-03-01", 5], [1, "2026-03-01", 9], [1, "2026-03-01", 2]]]], "Two visits had no purchase, and one visit had three. Nobody bought once or twice, so those rows show 0.",
  lambda n: (lambda v: [[list(x) for x in v], [[*pick(v), r(1, 9)] for _ in range(r(0, n * 2))]])(some(n, [(m, day(d)) for m in range(1, 9) for d in range(6)])), """
WITH RECURSIVE counted AS (
    SELECT v.member, v.day, COUNT(p.amount) AS purchases
    FROM Visit AS v
    LEFT JOIN Purchase AS p ON p.member = v.member AND p.day = v.day
    GROUP BY v.member, v.day
), numbers(n) AS (
    SELECT 0
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < (SELECT MAX(purchases) FROM counted)
)
SELECT n AS purchases, COUNT(c.member) AS visits
FROM numbers
LEFT JOIN counted AS c ON c.purchases = n
GROUP BY n
""", """
WITH c AS (SELECT (SELECT COUNT(*) FROM Purchase AS p WHERE p.member = v.member AND p.day = v.day) AS k FROM Visit AS v),
n AS (SELECT 0 AS i UNION SELECT ROW_NUMBER() OVER () FROM Purchase)
SELECT i AS purchases, (SELECT COUNT(*) FROM c WHERE k = i) AS visits FROM n WHERE i <= COALESCE((SELECT MAX(k) FROM c), 0)""",
  [(("LEFT JOIN counted", "JOIN counted"), "wrong_join"), (("COUNT(p.amount)", "COUNT(*)"), "off_by_one")],
  "Where do the rows for numbers come from that never happened?|Make the numbers yourself, and attach the visits to them.|Count the purchases of each visit, zero included. Build the numbers from 0 to the largest count with a recursive query. Join the counts to them and keep empty numbers.")

E("Task Before Last", "row-ranking", "get-the-second-most-recent-activity", [T("Work", "member:t task:t began:t ended:t", "A member never does two tasks at once, and `began` differs for each row of a member.")], "member task began ended",
  "Return for each member the second newest task, by `began`. If a member has only one task, return that one.",
  [[[["Ann", "sew", "2026-03-01", "2026-03-02"], ["Ann", "paint", "2026-03-05", "2026-03-06"], ["Ann", "carve", "2026-03-08", "2026-03-09"], ["Bo", "sew", "2026-03-04", "2026-03-04"]]]], "Ann painted before she carved. Bo has only one task.",
  lambda n: [[[m, pick(["sew", "paint", "carve"]), day(d), day(d + r(0, 1))] for m, d in some(n, [(m, d) for m in ("Ann", "Bo", "Cy", "Di", "Ed", "Flo") for d in range(0, 20, 2)])]], """
WITH numbered AS (
    SELECT member, task, began, ended,
           ROW_NUMBER() OVER (PARTITION BY member ORDER BY began DESC) AS place,
           COUNT(*) OVER (PARTITION BY member) AS tasks
    FROM Work
)
SELECT member, task, began, ended
FROM numbered
WHERE place = 2 OR tasks = 1
""", """
SELECT member, task, began, ended FROM Work AS w
WHERE (SELECT COUNT(*) FROM Work AS n WHERE n.member = w.member AND n.began > w.began) = 1 OR (SELECT COUNT(*) FROM Work AS a WHERE a.member = w.member) = 1""",
  [((" OR tasks = 1", ""), "missed_empty"), (("ORDER BY began DESC", "ORDER BY began"), "wrong_order")],
  "How do you notice that a member has one task only?|Put a number and the size of the group beside each task.|Number the tasks of each member from the newest, and count them in the same step. Keep number 2, or the only task.")

E("Rent by the Year", "date-work", "total-sales-amount-by-year", [T("Boat", "id name:t", "`id` is unique."), T("Rental", "boat start:t stop:t per_day", "Each boat has at most one row. `start` and `stop` both count as days of the rental and lie in 2024 to 2026.")], "boat name year total",
  "A rental runs from `start` to `stop`, both days included, and brings `per_day` for each day. Split it by calendar year. Return `boat`, `name`, `year` and the `total` of that year, with only the year as text. Leave out years without a rental day. Every rented boat is in the Boat table.",
  [[[[1, "Swan"], [2, "Gull"]], [[1, "2024-12-30", "2025-01-02", 10], [2, "2026-05-01", "2026-05-01", 7]]]], "Swan was rented for two days in 2024 and two days in 2025.",
  lambda n: [[[i, pick(["Swan", "Gull", "Tern"])] for i in range(1, n + 1)], [[i, day(a, date(2024, 1, 1)), day(min(1095, a + pick([0, 1, 40, 366, 700])), date(2024, 1, 1)), r(1, 20)] for i in range(1, n + 1) for a in [r(0, 1095)]]], """
WITH years AS (
    SELECT '2024' AS year UNION ALL SELECT '2025' UNION ALL SELECT '2026'
), parts AS (
    -- The part of the rental that lies inside of the year
    SELECT r.boat, y.year, r.per_day,
           MAX(r.start, y.year || '-01-01') AS begins,
           MIN(r.stop, y.year || '-12-31') AS finishes
    FROM Rental AS r
    CROSS JOIN years AS y
)
SELECT p.boat, b.name, p.year,
       CAST(JULIANDAY(p.finishes) - JULIANDAY(p.begins) + 1 AS INT) * p.per_day AS total
FROM parts AS p
JOIN Boat AS b ON b.id = p.boat
WHERE p.begins <= p.finishes
""", """
WITH RECURSIVE d(boat, day, stop, pay) AS (SELECT boat, start, stop, per_day FROM Rental UNION ALL SELECT boat, DATE(day, '+1 day'), stop, pay FROM d WHERE day < stop)
SELECT d.boat, name, SUBSTR(day, 1, 4) AS year, SUM(pay) AS total FROM d JOIN Boat ON id = d.boat GROUP BY d.boat, name, year""",
  [(("JULIANDAY(p.begins) + 1", "JULIANDAY(p.begins)"), "off_by_one")],
  "Which days of the rental fall into one year?|Cut the rental at the borders of each year.|Pair every rental with every year. Take the later start and the earlier end of the two. If the start is not after the end, count the days, both ends included, and multiply.")

E("Never Best nor Worst", "exists-check", "find-the-quiet-students-in-all-exams", [T("Student", "id name:t", "`id` is unique."), T("Result", "exam student score", "A student has at most one row per exam.")], "id name",
  "A student is quiet if they took at least one exam and never had the highest or the lowest score of any exam they took. Everyone who shares the highest score has it, and the same goes for the lowest. Return `id` and `name` of all quiet students.",
  [[[[1, "Ann"], [2, "Bo"], [3, "Cy"], [4, "Di"]], [[7, 1, 50], [7, 2, 70], [7, 3, 90], [8, 1, 60]]]], "In exam 7, Bo lies between Ann and Cy. Di took no exam.",
  lambda n: [[[i, "S" + str(i)] for i in range(1, n + 1)], [[e, s, 10 * r(1, 9)] for e, s in some(n * 2, [(e, s) for e in range(1, 4) for s in range(1, n + 1)])]], """
WITH ranked AS (
    SELECT student,
           RANK() OVER (PARTITION BY exam ORDER BY score) AS from_low,
           RANK() OVER (PARTITION BY exam ORDER BY score DESC) AS from_high
    FROM Result
)
SELECT s.id, s.name
FROM Student AS s
JOIN ranked AS r ON r.student = s.id
GROUP BY s.id, s.name
HAVING MIN(r.from_low) > 1 AND MIN(r.from_high) > 1
""", """
SELECT id, name FROM Student AS s WHERE EXISTS (SELECT 1 FROM Result WHERE student = s.id) AND NOT EXISTS (
    SELECT 1 FROM Result AS r WHERE r.student = s.id AND (r.score = (SELECT MAX(score) FROM Result WHERE exam = r.exam) OR r.score = (SELECT MIN(score) FROM Result WHERE exam = r.exam)))""",
  [((" AND MIN(r.from_high) > 1", ""), "misread"), (("RANK() OVER (PARTITION BY exam ORDER BY score) AS", "ROW_NUMBER() OVER (PARTITION BY exam ORDER BY score) AS"), "wrong_order")],
  "Is one exam enough to disqualify a student?|Rank every result twice: from the lowest and from the highest score.|A student who is ever first in one of the two rankings is out. `RANK` gives shared scores the same place. Keep students whose best place in both rankings is above 1.")

E("Weekday Shelf", "pivot", "sales-by-day-of-the-week", [T("Good", "id kind:t", "`id` is unique."), T("Bought", "day:t good amount", "Every `good` exists in `Good`.")], "kind monday tuesday wednesday thursday friday saturday sunday",
  "Return one row for every `kind` of good, with the amount bought on each weekday in the columns `monday` to `sunday`. A kind that was never bought still appears. Use 0 for days without a purchase.",
  [[[[1, "Tea"], [2, "Tea"], [3, "Jam"]], [["2026-03-02", 1, 4], ["2026-03-09", 2, 3], ["2026-03-08", 1, 1]]]], "March 2 and March 9 are Mondays, and March 8 is a Sunday. Jam was never bought.",
  lambda n: [[[i, pick(["Tea", "Jam", "Rice"])] for i in range(1, n + 1)], [[day(r(0, 20)), r(1, n), r(1, 9)] for _ in range(n * 2)]], """
SELECT g.kind,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '1' THEN b.amount ELSE 0 END) AS monday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '2' THEN b.amount ELSE 0 END) AS tuesday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '3' THEN b.amount ELSE 0 END) AS wednesday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '4' THEN b.amount ELSE 0 END) AS thursday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '5' THEN b.amount ELSE 0 END) AS friday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '6' THEN b.amount ELSE 0 END) AS saturday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '0' THEN b.amount ELSE 0 END) AS sunday
FROM Good AS g
LEFT JOIN Bought AS b ON b.good = g.id
GROUP BY g.kind
""", """
WITH t AS (SELECT kind, CAST(JULIANDAY(day) + 0.5 AS INT) % 7 AS d, SUM(amount) AS a FROM Bought JOIN Good ON id = good GROUP BY 1, 2)
SELECT kind, """ + ", ".join(f"COALESCE((SELECT a FROM t WHERE t.kind = k.kind AND d = {i}), 0) AS {w}" for i, w in enumerate("monday tuesday wednesday thursday friday saturday sunday".split())) + " FROM (SELECT DISTINCT kind FROM Good) AS k",
  [(("LEFT JOIN", "JOIN"), "wrong_join"), (("= '0' THEN", "= '7' THEN"), "off_by_one")],
  "How do you find the weekday of a date?|Turn weekdays into columns with one `CASE` for each.|`STRFTIME('%w', day)` gives 0 for Sunday up to 6 for Saturday. Add up the amounts of each weekday inside of `SUM`. Start from the goods, so that a kind without purchases stays.")

E("Fleet Through the Year", "running-totals", "hopper-company-queries-i", [T("Driver", "id joined:t", "`id` is unique."), T("Trip", "id day:t", "`id` is unique."), T("Taken", "trip driver", "Each trip is taken at most once.")], "month drivers trips",
  "For each month of 2026, from 1 to 12, return the `month` as a number, how many `drivers` had joined by the end of that month, also in earlier years, and how many `trips` with a day in that month were taken by a driver. Every driver in Taken is in the Driver table.",
  [[[[1, "2025-11-04"], [2, "2026-02-20"], [3, "2027-01-01"]], [[1, "2026-02-01"], [2, "2026-02-03"], [3, "2025-02-01"]], [[1, 1], [3, 1]]]], "Trip 2 was never taken and trip 3 belongs to 2025. Driver 2 counts from February on.",
  lambda n: [[[i, day(r(-200, 420), date(2026, 1, 1))] for i in range(1, n + 1)], [[i, day(r(-60, 420), date(2026, 1, 1))] for i in range(1, n + 1)], [[i, r(1, n)] for i in some(r(0, n), range(1, n + 1))]], """
WITH RECURSIVE months(month, name) AS (
    SELECT 1, '2026-01'
    UNION ALL
    SELECT month + 1, '2026-' || SUBSTR('0' || (month + 1), -2) FROM months WHERE month < 12
)
SELECT m.month,
       (SELECT COUNT(*) FROM Driver WHERE SUBSTR(joined, 1, 7) <= m.name) AS drivers,
       (SELECT COUNT(*) FROM Trip AS t JOIN Taken AS k ON k.trip = t.id WHERE SUBSTR(t.day, 1, 7) = m.name) AS trips
FROM months AS m
""", """
WITH RECURSIVE n(m) AS (SELECT 1 UNION ALL SELECT m + 1 FROM n WHERE m < 12),
j AS (SELECT CASE WHEN joined < '2026-01-01' THEN 1 ELSE CAST(SUBSTR(joined, 6, 2) AS INT) END AS m, COUNT(*) AS c FROM Driver WHERE joined < '2027-01-01' GROUP BY 1),
t AS (SELECT CAST(SUBSTR(day, 6, 2) AS INT) AS m, COUNT(*) AS c FROM Trip JOIN Taken ON trip = id WHERE day BETWEEN '2026-01-01' AND '2026-12-31' GROUP BY 1)
SELECT n.m AS month, SUM(COALESCE(j.c, 0)) OVER (ORDER BY n.m) AS drivers, COALESCE(t.c, 0) AS trips FROM n LEFT JOIN j ON j.m = n.m LEFT JOIN t ON t.m = n.m""",
  [(("joined, 1, 7) <= m.name", "joined, 1, 7) = m.name"), "misread"), ((" JOIN Taken AS k ON k.trip = t.id", ""), "wrong_join")],
  "Does a driver who joined last year count in January?|Make the twelve months first, then fill in the two numbers.|Build the months with a recursive query. Count the drivers who joined up to the end of the month, not only in it. Count the taken trips whose day lies in the month.")

E("Three Month Average", "running-totals", "hopper-company-queries-iii", [T("Trip", "id day:t", "`id` is unique."), T("Taken", "trip km minutes", "Each trip is taken at most once.")], "month km minutes",
  "For each start month from 1 to 10 of 2026, look at the window of three months that begins with it. Add up the km of all taken trips in the window and divide by 3. Do the same with the minutes. Return `month`, `km` and `minutes`, both rounded to two decimals. Months without trips count as 0.",
  [[[[1, "2026-01-05"], [2, "2026-03-09"], [3, "2026-12-31"], [4, "2026-05-01"]], [[1, 10, 30], [2, 5, 12], [3, 9, 9]]]], "The window of month 1 holds trips 1 and 2: 15 km divided by 3 is 5. Trip 4 was never taken.",
  lambda n: [[[i, day(r(-30, 400), date(2026, 1, 1))] for i in range(1, n + 1)], [[i, r(1, 50), r(1, 90)] for i in some(r(1, n), range(1, n + 1))]], """
WITH RECURSIVE months(month) AS (
    SELECT 1
    UNION ALL
    SELECT month + 1 FROM months WHERE month < 12
), monthly AS (
    SELECT m.month, COALESCE(SUM(k.km), 0) AS km, COALESCE(SUM(k.minutes), 0) AS minutes
    FROM months AS m
    LEFT JOIN Trip AS t ON t.day LIKE '2026-%' AND CAST(SUBSTR(t.day, 6, 2) AS INT) = m.month
    LEFT JOIN Taken AS k ON k.trip = t.id
    GROUP BY m.month
), windows AS (
    SELECT month,
           ROUND(SUM(km) OVER w / 3.0, 2) AS km,
           ROUND(SUM(minutes) OVER w / 3.0, 2) AS minutes
    FROM monthly
    WINDOW w AS (ORDER BY month ROWS BETWEEN CURRENT ROW AND 2 FOLLOWING)
)
SELECT month, km, minutes
FROM windows
WHERE month <= 10
""", """
WITH RECURSIVE n(m) AS (SELECT 1 UNION ALL SELECT m + 1 FROM n WHERE m < 10)
SELECT m AS month, ROUND(COALESCE(SUM(km), 0) / 3.0, 2) AS km, ROUND(COALESCE(SUM(minutes), 0) / 3.0, 2) AS minutes
FROM n LEFT JOIN (SELECT CAST(SUBSTR(day, 6, 2) AS INT) AS mm, km, minutes FROM Trip JOIN Taken ON trip = id WHERE day >= '2026-01-01' AND day < '2027-01-01') ON mm BETWEEN m AND m + 2 GROUP BY m""",
  [(("CURRENT ROW AND 2 FOLLOWING", "2 PRECEDING AND CURRENT ROW"), "misread"), (("month < 12", "month < 10"), "off_by_one")],
  "Which months belong to the window that begins in month 10?|First one row per month, also for empty months, then a window over three rows.|Add up km and minutes for all twelve months, with 0 for empty ones. A window frame from the current row to two rows after it gives the sum of three months. Keep only the first ten.")

E("Pages Your Friends Like", "anti-join", "page-recommendations-ii", [T("Friend", "one two", "Each friendship appears once, in either direction."), T("Likes", "member page", "Each pair is unique.")], "member page friends",
  "Suggest a page to a member if at least one friend likes it and the member does not like it yet. Return `member`, `page` and the number of `friends` who like it.",
  [[[[4, 5], [6, 4]], [[5, 30], [6, 30], [6, 12], [4, 12]]]], "Friends 5 and 6 of member 4 like page 30. Page 12 is suggested to member 5, because friend 4 likes it. Member 4 already likes it.",
  lambda n: (lambda m: [[list(pick([(a, b), (b, a)])) for a, b in some(n, [(a, b) for a in range(1, m) for b in range(a + 1, m + 1)])], [list(x) for x in some(n, [(a, p) for a in range(1, m + 1) for p in (71, 72, 73, 74)])]])(max(2, n // 3 + 2)), """
WITH pairs AS (
    SELECT one AS member, two AS friend FROM Friend
    UNION ALL
    SELECT two, one FROM Friend
)
SELECT p.member, l.page, COUNT(*) AS friends
FROM pairs AS p
JOIN Likes AS l ON l.member = p.friend
LEFT JOIN Likes AS own ON own.member = p.member AND own.page = l.page
WHERE own.member IS NULL
GROUP BY p.member, l.page
""", """
SELECT m.member, l.page, COUNT(DISTINCT l.member) AS friends
FROM (SELECT one AS member FROM Friend UNION SELECT two FROM Friend) AS m
JOIN Friend AS f ON m.member IN (f.one, f.two) JOIN Likes AS l ON l.member = CASE WHEN f.one = m.member THEN f.two ELSE f.one END
WHERE NOT EXISTS (SELECT 1 FROM Likes AS x WHERE x.member = m.member AND x.page = l.page) GROUP BY m.member, l.page""",
  [(("    UNION ALL\n    SELECT two, one FROM Friend\n", ""), "misread"), (("WHERE own.member IS NULL\n", ""), "wrong_join")],
  "Does a friendship work in both directions?|Write every friendship down twice, then follow it to the likes.|Make a list with each member and each of their friends. Join the pages of the friends, and drop those the member already likes. Count the friends for each page.")

E("Same Songs Same Day", "self-join", "leetcodify-friends-recommendations", [T("Heard", "member song day:t", "Rows can repeat."), T("Friend", "one two", "`one` is smaller than `two`, and each pair is unique.")], "member suggestion",
  "Suggest two members to each other if they are not friends yet and heard at least three different songs in common on the same day. Return both directions: `member` and `suggestion`. Each pair appears once per direction, even if it fits on several days.",
  [[[[4, 21, '2026-05-02'], [4, 22, '2026-05-02'], [4, 23, '2026-05-02'], [5, 21, '2026-05-02'], [5, 22, '2026-05-02'], [5, 23, '2026-05-02'], [6, 22, '2026-05-02'], [6, 23, '2026-05-02'], [6, 24, '2026-05-02']], [[5, 6]]]], "Members 4 and 5 heard the same three songs. Members 4 and 6 have only two in common.",
  lambda n: [[[r(1, 5), r(10, 14), day(r(0, 1))] for _ in range(n * 3)], [list(x) for x in some(r(0, 4), [(a, b) for a in range(1, 5) for b in range(a + 1, 6)])]], """
WITH shared AS (
    SELECT a.member AS one, b.member AS two
    FROM Heard AS a
    JOIN Heard AS b ON b.day = a.day AND b.song = a.song AND b.member > a.member
    GROUP BY a.member, b.member, a.day
    HAVING COUNT(DISTINCT a.song) >= 3
), fresh AS (
    SELECT one, two FROM shared
    EXCEPT
    SELECT one, two FROM Friend
)
SELECT one AS member, two AS suggestion FROM fresh
UNION
SELECT two, one FROM fresh
""", """
WITH h AS (SELECT DISTINCT member, song, day FROM Heard)
SELECT DISTINCT a.member, b.member AS suggestion FROM h AS a JOIN h AS b ON a.day = b.day AND a.song = b.song AND a.member <> b.member
WHERE NOT EXISTS (SELECT 1 FROM Friend WHERE one = MIN(a.member, b.member) AND two = MAX(a.member, b.member)) GROUP BY a.member, b.member, a.day HAVING COUNT(*) > 2""",
  [(("COUNT(DISTINCT a.song)", "COUNT(*)"), "wrong_duplicates"), (("GROUP BY a.member, b.member, a.day", "GROUP BY a.member, b.member"), "wrong_group")],
  "What must be equal in the two rows you compare?|Join the table with itself on the day and the song.|Group the matches by both members and the day, and count different songs. Remove pairs that are friends. At the end, list every pair in both directions.")

E("First and Last Call", "top-per-group", "first-and-last-call-on-the-same-day", [T("Call", "caller receiver at:t", "`at` is a time like `2026-03-01 09:15`. No two calls have the same time.")], "member",
  "Return every `member` for whom there is at least one day on which the first and the last call were with the same person. It does not matter who called whom. A day with one call fits too.",
  [[[[1, 2, "2026-03-01 08:00"], [3, 1, "2026-03-01 12:00"], [2, 1, "2026-03-01 20:00"], [4, 5, "2026-03-02 09:00"], [5, 6, "2026-03-02 10:00"]]]], "Member 1 began and ended March 1 with member 2, and so did 2 with 1. Members 3, 4 and 6 had one call on their day. Member 5 spoke first with 4 and last with 6.",
  lambda n: [[[a, b, f"{day(t // 6)} {8 + t % 6 * 2:02}:{r(0, 59):02}"] for t in some(n, range(0, 60)) for a, b in [random.sample(range(1, 6), 2)]]], """
WITH both AS (
    SELECT caller AS member, receiver AS other, at FROM Call
    UNION ALL
    SELECT receiver, caller, at FROM Call
), ends AS (
    SELECT member,
           FIRST_VALUE(other) OVER (PARTITION BY member, DATE(at) ORDER BY at) AS early,
           FIRST_VALUE(other) OVER (PARTITION BY member, DATE(at) ORDER BY at DESC) AS late
    FROM both
)
SELECT DISTINCT member
FROM ends
WHERE early = late
""", """
WITH b AS (SELECT caller AS m, receiver AS o, at, SUBSTR(at, 1, 10) AS d FROM Call UNION ALL SELECT receiver, caller, at, SUBSTR(at, 1, 10) FROM Call),
e AS (SELECT m, d, MIN(at) AS f, MAX(at) AS l FROM b GROUP BY m, d)
SELECT DISTINCT e.m AS member FROM e JOIN b AS x ON x.m = e.m AND x.at = e.f JOIN b AS y ON y.m = e.m AND y.at = e.l WHERE x.o = y.o""",
  [(("PARTITION BY member, DATE(at) ORDER BY at DESC", "PARTITION BY member ORDER BY at DESC"), "wrong_group"), (("    UNION ALL\n    SELECT receiver, caller, at FROM Call\n", ""), "misread")],
  "Is a member always the caller?|Write each call down from both sides.|For every member and day, find the partner of the earliest and of the latest call. `FIRST_VALUE` with both orders does that. Keep members with an equal pair on some day.")

E("Best Winning Run", "gaps-and-islands", "longest-winning-streak", [T("Duel", "player day:t result:t", "`result` is `win`, `draw` or `loss`. A player has at most one duel per day.")], "player best",
  "A winning run is a series of wins of one player without a draw or a loss between them. Days without a duel do not break it. Return for each `player` the length of the longest winning run as `best`, or 0 without a win.",
  [[[[1, "2026-03-01", "win"], [1, "2026-03-04", "win"], [1, "2026-03-05", "draw"], [1, "2026-03-06", "win"], [2, "2026-03-01", "loss"]]]], "Player 1 won twice in a row before the draw. Player 2 never won.",
  lambda n: [[[p, day(d), pick(["win", "win", "draw", "loss"])] for p, d in some(n * 2, [(p, d) for p in range(1, 5) for d in range(25)])]], """
WITH runs AS (
    -- The number of failures so far stays the same during one run.
    SELECT player, result,
           SUM(result <> 'win') OVER (PARTITION BY player ORDER BY day) AS run
    FROM Duel
), lengths AS (
    SELECT player, run, SUM(result = 'win') AS wins
    FROM runs
    GROUP BY player, run
)
SELECT player, MAX(wins) AS best
FROM lengths
GROUP BY player
""", """
WITH a AS (SELECT player, day, result, ROW_NUMBER() OVER (PARTITION BY player ORDER BY day) AS n FROM Duel),
w AS (SELECT player, n - ROW_NUMBER() OVER (PARTITION BY player ORDER BY day) AS g FROM a WHERE result = 'win'),
c AS (SELECT player, COUNT(*) AS k FROM w GROUP BY player, g)
SELECT p.player, COALESCE((SELECT MAX(k) FROM c WHERE c.player = p.player), 0) AS best FROM (SELECT DISTINCT player FROM Duel) AS p""",
  [(("SUM(result = 'win') AS wins", "COUNT(*) AS wins"), "off_by_one"), (("SUM(result <> 'win')", "SUM(result = 'loss')"), "misread")],
  "What stays the same during a winning run?|Count the draws and losses so far. Wins with the same count belong together.|A running total of failures splits the duels of a player into groups. Count the wins inside of each group and take the largest. A player without wins gets 0.")

E("Hiring on a Budget", "running-totals", "the-number-of-seniors-and-juniors-to-join-the-company", [T("Applicant", "id level:t pay", "`id` is unique, `level` is `senior` or `junior`, and no two applicants of one level ask for the same `pay`.")], "level hired",
  "A workshop has 70000 to spend on monthly pay. First it hires as many seniors as it can, the cheapest first. With the money left it hires as many juniors as it can, again the cheapest first. Return two rows with `level` (`senior`, `junior`) and the number `hired`.",
  [[[[1, 'senior', 45000], [2, 'senior', 28000], [3, 'senior', 26000], [4, 'junior', 12000], [5, 'junior', 9000]]]], "Seniors 2 and 3 cost 54000, and a third does not fit. With 16000 left, junior 5 comes first for 9000, and the remaining 7000 is not enough for junior 4.",
  lambda n: [(lambda s, j: [[i, a, p] for i, (a, p) in enumerate([("senior", x) for x in s] + [("junior", x) for x in j], 1)])(some(r(0, n), range(5000, 90000, 5000)), some(r(0, n), range(5000, 60000, 5000)))], """
WITH costs AS (
    SELECT level, SUM(pay) OVER (PARTITION BY level ORDER BY pay) AS upto
    FROM Applicant
), seniors AS (
    SELECT COUNT(*) AS hired, COALESCE(MAX(upto), 0) AS spent
    FROM costs
    WHERE level = 'senior' AND upto <= 70000
)
SELECT 'senior' AS level, hired FROM seniors
UNION ALL
SELECT 'junior', COUNT(*)
FROM costs
WHERE level = 'junior' AND upto <= 70000 - (SELECT spent FROM seniors)
""", """
WITH s AS (SELECT pay, (SELECT SUM(b.pay) FROM Applicant AS b WHERE b.level = a.level AND b.pay <= a.pay) AS t FROM Applicant AS a WHERE level = 'senior'),
j AS (SELECT (SELECT SUM(b.pay) FROM Applicant AS b WHERE b.level = a.level AND b.pay <= a.pay) AS t FROM Applicant AS a WHERE level = 'junior')
SELECT 'junior' AS level, (SELECT COUNT(*) FROM j WHERE t + COALESCE((SELECT SUM(pay) FROM s WHERE s.t <= 70000), 0) <= 70000) AS hired
UNION ALL SELECT 'senior', (SELECT COUNT(*) FROM s WHERE t <= 70000)""",
  [(("COALESCE(MAX(upto), 0)", "MAX(upto)"), "missed_null"), ((" - (SELECT spent FROM seniors)", ""), "misread")],
  "How much money is left when no senior can be hired?|Add up the pay from the cheapest applicant on, for each level.|The running total says what it costs to hire everybody up to this one. Count the seniors within the budget and note the largest total. The juniors must fit into the rest.")

E("Growing Every Year", "gaps-and-islands", "customers-with-strictly-increasing-purchases", [T("Bill", "id customer day:t price", "`id` is unique.")], "customer",
  "Add up the bills of each customer for every calendar year, from the year of the first bill to the year of the last one. A year in between without a bill counts as 0. Return each `customer` whose totals grow strictly from year to year. A customer with bills in one year only fits as well.",
  [[[[1, 1, "2023-05-01", 10], [2, 1, "2024-02-01", 25], [3, 1, "2025-02-01", 30], [4, 2, "2023-01-01", 5], [5, 2, "2025-01-01", 50], [6, 3, "2024-07-07", 9], [7, 4, "2024-01-02", 10], [8, 4, "2025-01-02", 10]]]], "Customer 2 has no bill in 2024, so the total falls to 0. Customer 3 has only one year. The totals of customer 4 are equal, so they do not grow.",
  lambda n: [[[i, r(1, n // 3 + 1), f"{pick([2022, 2023, 2024, 2025])}-0{r(1, 9)}-1{r(0, 9)}", 10 * r(1, 3)] for i in range(1, n + 1)]], """
WITH totals AS (
    SELECT customer, CAST(SUBSTR(day, 1, 4) AS INT) AS year, SUM(price) AS total
    FROM Bill
    GROUP BY customer, year
), steps AS (
    SELECT customer, year, total,
           LAG(year) OVER (PARTITION BY customer ORDER BY year) AS year_before,
           LAG(total) OVER (PARTITION BY customer ORDER BY year) AS total_before
    FROM totals
)
SELECT customer
FROM steps
GROUP BY customer
HAVING SUM(year_before IS NOT NULL AND (year - year_before > 1 OR total <= total_before)) = 0
""", """
WITH t AS (SELECT customer, SUBSTR(day, 1, 4) + 0 AS y, SUM(price) AS s FROM Bill GROUP BY 1, 2)
SELECT DISTINCT customer FROM t AS a WHERE NOT EXISTS (
    SELECT 1 FROM t AS b WHERE b.customer = a.customer AND b.y > (SELECT MIN(y) FROM t WHERE customer = a.customer) AND NOT EXISTS (SELECT 1 FROM t AS c WHERE c.customer = b.customer AND c.y = b.y - 1 AND c.s < b.s))""",
  [(("year - year_before > 1 OR ", ""), "misread"), (("total <= total_before", "total < total_before"), "off_by_one")],
  "What does a missing year do to the growth?|Put the total of the year before beside each year.|Add up per customer and year. `LAG` brings the year and the total before. A gap of more than one year, or a total that is not larger, breaks the rule. Keep customers without a break.")

E("Known by How Many", "funnel-and-share", "popularity-percentage", [T("Friend", "one two", "Each pair is unique, and a friendship appears in one direction only.")], "member percentage",
  "A member is anybody who appears in the table. Return for each `member` the share of friends among all members as `percentage`: the number of friends, divided by the number of members, times 100, rounded to two decimals.",
  [[[[1, 5], [5, 2], [5, 3], [1, 2]]]], "There are four members. Member 5 has three friends, which is 75 percent.",
  lambda n: [[list(pick([(a, b), (b, a)])) for a, b in some(n, [(a, b) for a in range(1, 10) for b in range(a + 1, 11)])]], """
WITH pairs AS (
    SELECT one AS member, two AS friend FROM Friend
    UNION ALL
    SELECT two, one FROM Friend
)
SELECT member, ROUND(100.0 * COUNT(*) / (SELECT COUNT(DISTINCT member) FROM pairs), 2) AS percentage
FROM pairs
GROUP BY member
""", """
WITH m AS (SELECT one AS i FROM Friend UNION SELECT two FROM Friend)
SELECT i AS member, ROUND((SELECT COUNT(*) FROM Friend WHERE i IN (one, two)) * 100.0 / COUNT(*) OVER (), 2) AS percentage FROM m""",
  [(("COUNT(DISTINCT member) FROM", "COUNT(*) FROM"), "wrong_duplicates"), (("100.0", "100"), "sql_slip")],
  "In which columns can a member stand?|Write each friendship down from both sides.|Now every member has one row per friend. Count them, and divide by the number of different members. Use 100.0, so that SQL does not cut off the decimals.")

E("Dearest Order", "top-per-group", "generate-the-invoice", [T("Goods", "id price", "`id` is unique."), T("Line", "orders goods quantity", "`orders` is the number of the order. Each pair of `orders` and `goods` is unique.")], "goods quantity cost",
  "The value of an order is the sum of quantity times price over its lines. Take the order with the highest value, and among equal ones the one with the smallest number. Return its lines with `goods`, `quantity` and `cost`, which is quantity times price. Everything that was ordered is in the Goods table.",
  [[[[1, 10], [2, 25]], [[7, 1, 5], [5, 2, 2], [9, 1, 1]]]], "Orders 5 and 7 are both worth 50, so the smaller number 5 wins.",
  lambda n: [[[i, 5 * r(1, 6)] for i in range(1, n + 1)], [[o, g, r(1, 4)] for o, g in some(n * 2, [(o, g) for o in range(1, n // 2 + 3) for g in range(1, n + 1)])]], """
WITH costs AS (
    SELECT l.orders, l.goods, l.quantity, l.quantity * g.price AS cost
    FROM Line AS l
    JOIN Goods AS g ON g.id = l.goods
), dearest AS (
    SELECT orders
    FROM costs
    GROUP BY orders
    ORDER BY SUM(cost) DESC, orders
    LIMIT 1
)
SELECT goods, quantity, cost
FROM costs
WHERE orders = (SELECT orders FROM dearest)
""", """
WITH c AS (SELECT orders, goods, quantity, quantity * price AS cost, SUM(quantity * price) OVER (PARTITION BY orders) AS v FROM Line JOIN Goods ON id = goods),
k AS (SELECT *, DENSE_RANK() OVER (ORDER BY v DESC, orders) AS n FROM c)
SELECT goods, quantity, cost FROM k WHERE n = 1""",
  [(("SUM(cost) DESC", "MAX(cost) DESC"), "misread"), (("DESC, orders", "DESC, orders DESC"), "wrong_order")],
  "Which order do you need, before you look at its lines?|Work out the cost of each line first, then the value of each order.|Add up the costs per order, sort by the sum and then by the number, and take the first. Then return the lines of that order.")
