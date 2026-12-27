"""SQL questions known from interviews, in our own words and with our own tables."""
import random
from datetime import date, timedelta
r = random.randint
P = []
def E(id, title, topic, method, level, slug, tables, columns, statement, solution, second, wrong, hints, shown, whys, more, **k):
    P.append(dict(id=id, title=title, topic=topic, method=method, level=level, leetcode=slug, tables=tables, columns=columns.split(", "), statement=statement,
                  solution=solution, second=second, wrong=wrong, hints=hints, shown=shown, whys=whys, more=more, **k))
def T(name, columns, note=""):
    return dict(name=name, columns=[[c.split()[0], (c.split() + ["TEXT"])[1].upper()] for c in columns.split(", ")], note=note)
def pick(*options): return random.choice(options)
def day(n, start="2026-01-01"): return (date.fromisoformat(start) + timedelta(n)).isoformat()
def uniq(rows, *key):
    """Keeps the first row for each key."""
    out = {}
    for row in rows:
        out.setdefault(tuple(row[k] for k in key) if key else tuple(row), row)
    return list(out.values())
def many(make, *sizes): return [make(n) for n in sizes]
NAMES = "Ann Bo Cy Dee Eli Fay Gus Hal Ivy Jo Kim Leo Mia Ned Oz Pia Quin Ray Sue Tom Uma Vic Wes Xia Yan Zed".split()
def name(i): return NAMES[i % 26] + (str(i // 26) if i >= 26 else "")

# Filter and sort
E("cold-washable-labels", "Cold and Washable", "sql-select", "filter-rows", "easy", "recyclable-and-low-fat-products",
  [T("Garment", "id int, cold, washable", "`id` is unique. `cold` and `washable` are 'Y' or 'N'.")], "id",
  "Find the garments that are both suited for cold days and washable. Return `id`.",
  "SELECT id\nFROM Garment\nWHERE cold = 'Y' AND washable = 'Y';", "SELECT id FROM Garment WHERE cold || washable = 'YY'",
  [((" AND ", " OR "), "misread")],
  ["Must one condition hold, or both?", "Two conditions in `WHERE` can be joined.", "Write one comparison for each column and join them with AND. A row stays only if both are true."],
  [dict(Garment=[[1, "Y", "N"], [2, "Y", "Y"], [3, "N", "Y"], [4, "Y", "Y"]])], ["Only 2 and 4 have Y twice."],
  lambda: [dict(Garment=[]), dict(Garment=[[1, "N", "N"]]), dict(Garment=[[5, "Y", "Y"]])] + many(lambda n: dict(Garment=[[i, pick("Y", "N"), pick("Y", "N")] for i in range(1, n)]), 6, 15, 60))

E("not-invited-by-two", "Not Invited by Number Two", "sql-select", "null-handling", "easy", "find-customer-referee",
  [T("Guest", "id int, name, invited_by int", "`id` is unique. `invited_by` is the id of another guest, or NULL if nobody invited this guest.")], "name",
  "Return the `name` of every guest who was not invited by guest 2. Guests whom nobody invited belong in the answer.",
  "SELECT name\nFROM Guest\nWHERE invited_by <> 2 OR invited_by IS NULL;", "SELECT name FROM Guest WHERE COALESCE(invited_by, 0) <> 2",
  [((" OR invited_by IS NULL", ""), "missed_null"), (("IS NULL", "= NULL"), "missed_null")],
  ["What does `NULL <> 2` give?", "A comparison with NULL is neither true nor false, so the row is dropped.", "Keep the rows with another number than 2, and add the rows without a number with `IS NULL`."],
  [dict(Guest=[[1, "Ann", None], [2, "Bo", None], [3, "Cy", 2], [4, "Dee", 1]])], ["Only Cy was invited by guest 2."],
  lambda: [dict(Guest=[]), dict(Guest=[[1, "Ann", 2]]), dict(Guest=[[7, "Ann", None]])] + many(lambda n: dict(Guest=[[i, name(i), pick(None, 1, 2, 2, 3)] for i in range(1, n)]), 7, 20, 60))

E("giant-lakes", "Giant Lakes", "sql-select", "filter-rows", "easy", "big-countries",
  [T("Lake", "name, area int, depth int", "`name` is unique. `area` is in square kilometres, `depth` in metres.")], "name, area, depth",
  "A lake is a giant if its area is at least 3000 or its depth is at least 400. Return `name`, `area` and `depth` of all giants.",
  "SELECT name, area, depth\nFROM Lake\nWHERE area >= 3000 OR depth >= 400;", "SELECT * FROM Lake WHERE area >= 3000 UNION SELECT * FROM Lake WHERE depth >= 400",
  [((" OR ", " AND "), "misread"), ((">= 3000", "> 3000"), "off_by_one")],
  ["Does a small but very deep lake count?", "One of two conditions is enough.", "Join both comparisons with OR. Check what happens exactly at the limits: at least means `>=`."],
  [dict(Lake=[["Blue", 5000, 90], ["Pin", 12, 400], ["Flat", 2999, 399], ["Edge", 3000, 5]])], ["Flat misses both limits by one."],
  lambda: [dict(Lake=[]), dict(Lake=[["A", 3000, 400]]), dict(Lake=[["A", 1, 1]])] + many(lambda n: dict(Lake=[[name(i), pick(3000, r(1, 6000)), pick(400, r(1, 800))] for i in range(n)]), 6, 20, 50))

E("own-photo-fans", "Fans of Their Own Photos", "sql-select", "sort-and-limit", "easy", "article-views-i",
  [T("PhotoView", "photo_id int, owner_id int, viewer_id int, seen_on", "One row for each time a photo was opened. Rows can repeat.")], "id",
  "Find everyone who looked at one of their own photos at least once. Return each person once as `id`, from small to large.",
  "SELECT DISTINCT owner_id AS id\nFROM PhotoView\nWHERE owner_id = viewer_id\nORDER BY id;", "SELECT viewer_id AS id FROM PhotoView WHERE owner_id = viewer_id GROUP BY viewer_id ORDER BY 1",
  [(("DISTINCT ", ""), "wrong_duplicates"), (("\nORDER BY id", "\nORDER BY id DESC"), "wrong_order")],
  ["Which two columns must hold the same person?", "Compare two columns of the same row, and remove repeats.", "Keep rows where owner and viewer are equal. The same person can appear many times, so use DISTINCT. Sort at the end."],
  [dict(PhotoView=[[5, 2, 2, '2026-01-02'], [6, 8, 8, '2026-01-03'], [5, 2, 2, '2026-01-09'], [7, 3, 8, '2026-01-09']])], ["2 did it twice but is listed once."],
  lambda: [dict(PhotoView=[]), dict(PhotoView=[[1, 2, 3, day(1)]])] + many(lambda n: dict(PhotoView=[[r(1, 9), r(1, 9), r(1, 9), day(r(0, 20))] for _ in range(n)]), 9, 30, 60, 90), compare="rows_in_order")

E("odd-and-lively", "Odd and Lively", "sql-select", "sort-and-limit", "easy", "not-boring-movies",
  [T("Play", "id int, title, review, score float", "`id` is unique. `score` goes from 0 to 10 and differs for each play.")], "id, title, review, score",
  "A theatre wants plays with an odd `id` whose `review` is not exactly `boring`. Return all four columns, highest `score` first.",
  "SELECT id, title, review, score\nFROM Play\nWHERE id % 2 = 1 AND review <> 'boring'\nORDER BY score DESC;", "SELECT * FROM Play WHERE NOT (id % 2 = 0 OR review = 'boring') ORDER BY -score",
  [(("id % 2 = 1", "id % 2 = 0"), "misread"), ((" DESC", ""), "wrong_order")],
  ["How do you test whether a number is odd?", "Use the remainder of a division by 2.", "`id % 2 = 1` keeps odd numbers. Add the condition on the review with AND and sort by score from high to low."],
  [dict(Play=[[1, 'Harbor', 'warm', 7.4], [3, 'Lantern', 'boring', 9.0], [4, 'Echo', 'witty', 8.2], [7, 'Comet', 'witty', 7.9]])], ["4 is even and 3 is boring."],
  lambda: [dict(Play=[]), dict(Play=[[4, "X", "boring", 1.5]]), dict(Play=[[7, "X", "not boring", 1.5]])] + many(lambda n: dict(Play=[[i, name(i), pick("boring", "great", "odd"), s / 10] for i, s in zip(range(1, n), random.sample(range(100), n))]), 6, 20, 60), compare="rows_in_order")

E("holiday-bonus", "Holiday Bonus", "sql-select", "case-labels", "easy", "calculate-special-bonus",
  [T("Clerk", "id int, name, pay int", "`id` is unique.")], "id, bonus",
  "Clerks with an odd `id` whose name does not begin with a capital M get a bonus as large as their pay. All others get 0. Return `id` and `bonus`, sorted by `id`.",
  "SELECT id,\n       CASE WHEN id % 2 = 1 AND name NOT LIKE 'M%' THEN pay ELSE 0 END AS bonus\nFROM Clerk\nORDER BY id;",
  "SELECT id, pay * (id % 2) * (substr(name, 1, 1) <> 'M') AS bonus FROM Clerk ORDER BY id",
  [((" ELSE 0", ""), "missed_null"), (("NOT LIKE 'M%'", "NOT LIKE '%M%'"), "misread")],
  ["Should clerks without a bonus disappear from the list?", "Every row stays. Only the value depends on a condition.", "Use CASE WHEN with both conditions, give the pay in one case and 0 otherwise. Without ELSE you would get NULL."],
  [dict(Clerk=[[1, "Ann", 300], [2, "Bo", 400], [3, "Mia", 500], [5, "Tom", 250]])], ["2 is even and Mia begins with M."],
  lambda: [dict(Clerk=[]), dict(Clerk=[[9, "Mo", 5]]), dict(Clerk=[[9, "TOM", 5], [3, "Tim", 7]])] + many(lambda n: dict(Clerk=[[i, name(r(0, 50)), r(100, 900)] for i in random.sample(range(1, 99), n)]), 6, 20, 60), compare="rows_in_order")

E("plank-triangles", "Plank Triangles", "sql-select", "case-labels", "easy", "triangle-judgement",
  [T("Plank", "x int, y int, z int", "The three lengths together are unique. All are positive.")], "x, y, z, triangle",
  "Each row holds three plank lengths. Add a column `triangle` that says `Yes` if the planks can form a triangle and `No` if not. In a triangle any two sides together are longer than the third. Return `x`, `y`, `z` and `triangle`.",
  "SELECT x, y, z,\n       CASE WHEN x + y > z AND x + z > y AND y + z > x THEN 'Yes' ELSE 'No' END AS triangle\nFROM Plank;",
  "SELECT x, y, z, iif(2 * max(x, y, z) < x + y + z, 'Yes', 'No') FROM Plank",
  [((" AND x + z > y AND y + z > x", ""), "misread"), (("x + y > z", "x + y >= z"), "off_by_one")],
  ["How many pairs of sides must you check?", "Three comparisons decide between two words.", "Write the three conditions joined with AND inside CASE WHEN, and give the two texts. Equal is not enough, because the triangle would be flat."],
  [dict(Plank=[[3, 4, 9], [6, 7, 8]])], ["3 + 4 is less than 9."],
  lambda: [dict(Plank=[]), dict(Plank=[[1, 2, 3], [3, 1, 2], [2, 3, 1]]), dict(Plank=[[5, 1, 1], [1, 5, 1], [1, 1, 5], [2, 2, 2]])] + many(lambda n: dict(Plank=uniq([[r(1, 12), r(1, 12), r(1, 12)] for _ in range(n)])), 6, 20, 60))

E("half-filled-forms", "Half-filled Forms", "sql-select", "set-operations", "easy", "employees-with-missing-information",
  [T("Contact", "member_id int, phone", "`member_id` is unique."), T("Address", "member_id int, city", "`member_id` is unique.")], "member_id",
  "A club keeps phone numbers and addresses in two tables. A form is half filled if a member appears in only one of them. Return the `member_id` of all such members, sorted from small to large.",
  "SELECT member_id\nFROM Contact\nWHERE member_id NOT IN (SELECT member_id FROM Address)\nUNION\nSELECT member_id\nFROM Address\nWHERE member_id NOT IN (SELECT member_id FROM Contact)\nORDER BY member_id;",
  "SELECT member_id FROM (SELECT member_id FROM Contact UNION ALL SELECT member_id FROM Address) GROUP BY member_id HAVING COUNT(*) = 1 ORDER BY 1",
  [('''SELECT c.member_id FROM Contact c LEFT JOIN Address a ON a.member_id = c.member_id WHERE a.member_id IS NULL ORDER BY 1''', "wrong_join")],
  ["Which two groups of members do you need?", "Find those missing on one side, those missing on the other, and put both lists together.", "Select the ids from the first table that are not in the second, and the other way round. UNION joins the two results. Or stack all ids and keep those that appear once."],
  [dict(Contact=[[3, '555'], [7, '556'], [8, '557']], Address=[[7, 'Rome'], [9, 'Oslo']])], ["7 is complete."],
  lambda: [dict(Contact=[], Address=[]), dict(Contact=[], Address=[[1, "A"]]), dict(Contact=[[3, "1"]], Address=[]), dict(Contact=[[3, "1"]], Address=[[3, "A"]])] + many(lambda n: dict(Contact=[[i, str(i)] for i in random.sample(range(n * 2), n)], Address=[[i, "C"] for i in random.sample(range(n * 2), n)]), 5, 20, 50), compare="rows_in_order")

E("one-price-per-line", "One Price per Line", "sql-select", "set-operations", "easy", "rearrange-products-table",
  [T("Flower", "id int, market int, kiosk int, online int", "`id` is unique. A price is NULL if the flower is not sold there.")], "id, shop, price",
  "The table has one price column for each shop. Turn it round: one row per flower and shop, with the columns `id`, `shop` (the text `market`, `kiosk` or `online`) and `price`. Leave out shops that do not sell the flower.",
  "SELECT id, 'market' AS shop, market AS price FROM Flower WHERE market IS NOT NULL\nUNION ALL\nSELECT id, 'kiosk', kiosk FROM Flower WHERE kiosk IS NOT NULL\nUNION ALL\nSELECT id, 'online', online FROM Flower WHERE online IS NOT NULL;",
  "WITH s(shop) AS (VALUES ('market'), ('kiosk'), ('online')), a AS (SELECT id, shop, CASE shop WHEN 'market' THEN market WHEN 'kiosk' THEN kiosk ELSE online END AS price FROM Flower CROSS JOIN s) SELECT * FROM a WHERE price IS NOT NULL",
  [((" WHERE online IS NOT NULL", ""), "missed_null"), (("SELECT id, 'online', online", "SELECT id, 'online', kiosk"), "misread")],
  ["How many rows can one flower have in the answer?", "Write one small query for each shop.", "Each query picks one price column, adds the name of the shop as fixed text and drops NULL. Stack the three results with UNION ALL."],
  [dict(Flower=[[3, 40, None, 55], [8, 60, 65, None]])], ["Flower 3 is not sold at the kiosk, and flower 8 is not sold online."],
  lambda: [dict(Flower=[]), dict(Flower=[[3, None, None, None]]), dict(Flower=[[3, 0, 0, None]])] + many(lambda n: dict(Flower=[[i, *[pick(None, r(1, 99), r(1, 99)) for _ in range(3)]] for i in range(n)]), 5, 20, 40))

E("tea-and-honey-no-milk", "Tea and Honey, No Milk", "sql-select", "set-operations", "medium", "customers-who-bought-products-a-and-b-but-not-c",
  [T("Buyer", "id int, name", "`id` is unique."), T("Sale", "id int, buyer_id int, item", "`id` is unique. A buyer can buy the same item often.")], "id, name",
  "A shop wants to offer milk to buyers who bought both `tea` and `honey` but never `milk`. Return their `id` and `name`, sorted by `id`.",
  "SELECT id, name\nFROM Buyer\nWHERE id IN (SELECT buyer_id FROM Sale WHERE item = 'tea')\n  AND id IN (SELECT buyer_id FROM Sale WHERE item = 'honey')\n  AND id NOT IN (SELECT buyer_id FROM Sale WHERE item = 'milk')\nORDER BY id;",
  "SELECT b.id, b.name FROM Buyer b JOIN Sale s ON s.buyer_id = b.id GROUP BY b.id, b.name HAVING SUM(item = 'tea') > 0 AND SUM(item = 'honey') > 0 AND SUM(item = 'milk') = 0 ORDER BY b.id",
  [('''SELECT DISTINCT b.id, b.name FROM Buyer b JOIN Sale s ON s.buyer_id = b.id WHERE s.item IN ('tea', 'honey') AND s.item <> 'milk' ORDER BY b.id''', "misread")],
  ["Can a single row of `Sale` be tea and honey at once?", "Ask three separate questions about each buyer.", "Check with IN whether the buyer is among those who bought tea, and again for honey. Use NOT IN for milk. Or group the sales by buyer and count each item."],
  [dict(Buyer=[[1, "Ann"], [2, "Bo"], [3, "Cy"]], Sale=[[1, 1, "tea"], [2, 1, "honey"], [3, 2, "tea"], [4, 2, "honey"], [5, 2, "milk"], [6, 3, "tea"]])], ["Bo already bought milk and Cy never bought honey."],
  lambda: [dict(Buyer=[], Sale=[]), dict(Buyer=[[1, "A"]], Sale=[]), dict(Buyer=[[1, "A"]], Sale=[[1, 1, "tea"], [2, 1, "tea"]])] + many(lambda n: dict(Buyer=[[i, name(i)] for i in range(1, n)], Sale=[[k, r(1, n - 1), pick("tea", "honey", "tea", "honey", "milk", "jam")] for k in range(3 * n)]), 5, 12, 30), compare="rows_in_order")

E("true-or-false-quiz", "True or False Quiz", "sql-select", "case-labels", "medium", "evaluate-boolean-expression",
  [T("Thing", "name, value int", "`name` is unique."), T("Claim", "left_name, sign, right_name", "The three columns together are unique. `sign` is '<', '>' or '='. Both names exist in `Thing`.")], "left_name, sign, right_name, verdict",
  "Each row of `Claim` compares the values of two things. Return `left_name`, `sign`, `right_name` and `verdict`, which is the text `true` or `false`.",
  "SELECT c.left_name, c.sign, c.right_name,\n       CASE WHEN c.sign = '>' AND a.value > b.value THEN 'true'\n            WHEN c.sign = '<' AND a.value < b.value THEN 'true'\n            WHEN c.sign = '=' AND a.value = b.value THEN 'true'\n            ELSE 'false' END AS verdict\nFROM Claim c\nJOIN Thing a ON a.name = c.left_name\nJOIN Thing b ON b.name = c.right_name;",
  "SELECT left_name, sign, right_name, CASE WHEN sign = substr('<=>', 2 + (d > 0) - (d < 0), 1) THEN 'true' ELSE 'false' END FROM (SELECT *, (SELECT value FROM Thing WHERE name = left_name) - (SELECT value FROM Thing WHERE name = right_name) AS d FROM Claim)",
  [(("b.name = c.right_name", "b.name = c.left_name"), "wrong_join")],
  ["Where do you find the two numbers to compare?", "Join the table of values twice, once for each side.", "Give the two copies different short names. Then use CASE: for each sign, check the matching comparison. Everything else is false."],
  [dict(Thing=[['a', 12], ['b', 30]], Claim=[['a', '>', 'b'], ['a', '<', 'b'], ['b', '=', 'b']])], [""],
  lambda: [dict(Thing=[["x", 1]], Claim=[]), dict(Thing=[["x", 1], ["y", 1]], Claim=[["x", "=", "y"], ["y", "<", "x"]])] + many(lambda n: dict(Thing=[[name(i), r(1, 4)] for i in range(n)], Claim=uniq([[name(r(0, n - 1)), pick("<", ">", "="), name(r(0, n - 1))] for _ in range(4 * n)])), 3, 6, 12, 20))

E("weak-riddles", "Weak Riddles", "sql-select", "filter-rows", "easy", "low-quality-problems",
  [T("Riddle", "id int, likes int, dislikes int", "`id` is unique. Each riddle has at least one vote.")], "id",
  "A riddle is weak if fewer than 60 percent of its votes are likes. Return the `id` of all weak riddles, sorted from small to large.",
  "SELECT id\nFROM Riddle\nWHERE likes * 1.0 / (likes + dislikes) < 0.6\nORDER BY id;", "SELECT id FROM Riddle WHERE likes * 5 < 3 * (likes + dislikes) ORDER BY id",
  [(("likes * 1.0 /", "likes /"), "python_slip"), (("< 0.6", "<= 0.6"), "off_by_one")],
  ["What is 3 / 5 in SQL when both are whole numbers?", "Work out likes divided by all votes, but not with whole numbers.", "Dividing two whole numbers drops the part after the point, so multiply by 1.0 first. Compare with 0.6 and sort."],
  [dict(Riddle=[[4, 30, 10], [7, 12, 8], [2, 5, 9], [9, 0, 4]])], ["7 has exactly 60 percent, so it is not weak."],
  lambda: [dict(Riddle=[]), dict(Riddle=[[1, 1, 0]]), dict(Riddle=[[2, 3, 2], [1, 2, 2]])] + many(lambda n: dict(Riddle=[[i, r(0, 9), r(1, 9)] for i in random.sample(range(99), n)]), 6, 20, 60), compare="rows_in_order")

# Group and count
E("subjects-per-tutor", "Subjects per Tutor", "sql-aggregate", "group-rows", "easy", "number-of-unique-subjects-taught-by-each-teacher",
  [T("Lesson", "tutor_id int, subject_id int, room int", "`subject_id` and `room` together are unique. A tutor can teach a subject in several rooms.")], "tutor_id, subjects",
  "Return each `tutor_id` with the number of different subjects this tutor teaches, as `subjects`.",
  "SELECT tutor_id, COUNT(DISTINCT subject_id) AS subjects\nFROM Lesson\nGROUP BY tutor_id;", "SELECT tutor_id, COUNT(*) FROM (SELECT DISTINCT tutor_id, subject_id FROM Lesson) GROUP BY tutor_id",
  [(("DISTINCT ", ""), "wrong_duplicates")],
  ["If someone teaches maths in two rooms, is that one subject or two?", "Make one group per tutor and count each subject once.", "GROUP BY collects the rows of a tutor. `COUNT(DISTINCT ...)` ignores repeats inside a group."],
  [dict(Lesson=[[4, 7, 1], [4, 7, 2], [4, 9, 1], [6, 8, 3]])], ["Tutor 4 teaches subjects 7 and 9."],
  lambda: [dict(Lesson=[]), dict(Lesson=[[5, 1, 1]])] + many(lambda n: dict(Lesson=uniq([[r(1, 5), r(1, 6), r(1, 30)] for _ in range(n)], 1, 2)), 8, 20, 50, 60))

E("busy-courses", "Busy Courses", "sql-aggregate", "filter-groups", "easy", "classes-more-than-5-students",
  [T("Signup", "student, course", "Both columns together are unique.")], "course",
  "Return every `course` with at least five students.",
  "SELECT course\nFROM Signup\nGROUP BY course\nHAVING COUNT(*) >= 5;", "SELECT course FROM (SELECT course, COUNT(student) AS n FROM Signup GROUP BY course) WHERE n >= 5",
  [((">= 5", "> 5"), "off_by_one")],
  ["Can WHERE see how many rows a group has?", "First group, then filter the groups.", "WHERE works on single rows before grouping. HAVING works on groups after it. Group by course and keep groups with a count of at least 5."],
  [dict(Signup=[[n, "chess"] for n in "ABCDE"] + [["A", "yoga"], ["B", "yoga"]])], ["Chess has exactly five."],
  lambda: [dict(Signup=[]), dict(Signup=[[n, "art"] for n in "ABCD"]), dict(Signup=[[n, "art"] for n in "ABCDEF"])] + many(lambda n: dict(Signup=uniq([[name(r(0, 12)), pick("art", "chess", "yoga", "judo", "piano")] for _ in range(n)])), 25, 35, 50))

E("fans-of-each-band", "Fans of Each Band", "sql-aggregate", "group-rows", "easy", "find-followers-count",
  [T("Fan", "band_id int, person_id int", "Both columns together are unique.")], "band_id, fans",
  "Return each `band_id` with its number of `fans`, sorted by `band_id`.",
  "SELECT band_id, COUNT(*) AS fans\nFROM Fan\nGROUP BY band_id\nORDER BY band_id;", "SELECT DISTINCT band_id, COUNT(*) OVER (PARTITION BY band_id) FROM Fan ORDER BY 1",
  [(("\nORDER BY band_id", "\nORDER BY fans, band_id DESC"), "wrong_order"), (("COUNT(*)", "SUM(person_id)"), "misread")],
  ["How many rows should each band have in the answer?", "One group per band, and count its rows.", "GROUP BY makes one row per band, COUNT(*) counts the rows in it. Sort by the band."],
  [dict(Fan=[[3, 1], [3, 2], [5, 3], [3, 5]])], [""],
  lambda: [dict(Fan=[]), dict(Fan=[[3, 3]])] + many(lambda n: dict(Fan=uniq([[r(0, 7), r(0, 30)] for _ in range(n)])), 6, 20, 40, 60), compare="rows_in_order")

E("shared-phone-numbers", "Shared Phone Numbers", "sql-aggregate", "filter-groups", "easy", "duplicate-emails",
  [T("Phone", "id int, number", "`id` is unique. `number` is never NULL.")], "number",
  "Some people gave the same phone number. Return each `number` that appears more than once, one row each.",
  "SELECT number\nFROM Phone\nGROUP BY number\nHAVING COUNT(*) > 1;", "SELECT DISTINCT a.number FROM Phone a JOIN Phone b ON a.number = b.number AND a.id < b.id",
  [("SELECT a.number FROM Phone a JOIN Phone b ON a.number = b.number AND a.id < b.id", "wrong_duplicates"), (("> 1", ">= 1"), "off_by_one")],
  ["What do two rows with the same number have in common?", "Put equal numbers in one group.", "Group by the number, count the rows of each group and keep groups with more than one row, using HAVING."],
  [dict(Phone=[[1, "555-1"], [2, "555-2"], [3, "555-1"], [4, "555-1"]])], ["555-1 appears three times but is listed once."],
  lambda: [dict(Phone=[]), dict(Phone=[[1, "9"]]), dict(Phone=[[1, "9"], [2, "9"]])] + many(lambda n: dict(Phone=[[i, "555-" + str(r(1, n))] for i in range(n)]), 6, 20, 60))

E("first-gym-visit", "First Gym Visit", "sql-aggregate", "group-rows", "easy", "game-play-analysis-i",
  [T("Visit", "member_id int, machine int, visit_date, sets int", "`member_id` and `visit_date` together are unique.")], "member_id, first_visit",
  "Return each `member_id` with the date of the first visit as `first_visit`.",
  "SELECT member_id, MIN(visit_date) AS first_visit\nFROM Visit\nGROUP BY member_id;", "SELECT member_id, visit_date FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY member_id ORDER BY visit_date) AS n FROM Visit) WHERE n = 1",
  [(("MIN(", "MAX("), "misread")],
  ["What makes a date the first one?", "The first date is the smallest one.", "Dates written as year-month-day sort correctly as text. Group by member and take MIN of the date."],
  [dict(Visit=[[4, 1, '2026-05-20', 3], [4, 2, '2026-05-08', 4], [9, 1, '2026-06-01', 2]])], [""],
  lambda: [dict(Visit=[]), dict(Visit=[[4, 1, "2025-12-31", 0], [4, 1, "2026-01-01", 0]])] + many(lambda n: dict(Visit=uniq([[r(1, 8), r(1, 4), day(r(0, 300)), r(0, 9)] for _ in range(n)], 0, 2)), 6, 20, 40, 60))

E("largest-lonely-number", "Largest Lonely Number", "sql-aggregate", "filter-groups", "easy", "biggest-single-number",
  [T("Raffle", "ticket int", "Tickets can repeat.")], "ticket",
  "In a raffle, only numbers that appear exactly once can win, and the largest of them does. Return it as `ticket`. If every number appears more than once, or there are none, return one row with NULL.",
  "SELECT MAX(ticket) AS ticket\nFROM (\n    SELECT ticket\n    FROM Raffle\n    GROUP BY ticket\n    HAVING COUNT(*) = 1\n);", "SELECT (SELECT ticket FROM Raffle GROUP BY ticket HAVING COUNT(*) = 1 ORDER BY ticket DESC LIMIT 1) AS ticket",
  [("SELECT ticket FROM Raffle GROUP BY ticket HAVING COUNT(*) = 1 ORDER BY ticket DESC LIMIT 1", "missed_null"), ("SELECT MAX(ticket) AS ticket FROM Raffle", "misread")],
  ["How would you list all numbers that appear once?", "Do it in two steps: first the lonely numbers, then the largest.", "Group and keep groups with one row. Put this query in brackets after FROM and take MAX of it. MAX of nothing gives one row with NULL, just as asked."],
  [dict(Raffle=[[7], [2], [9], [9], [4], [7]]), dict(Raffle=[[8], [8]])], ["Lonely are 2 and 4.", "There is no lonely number."],
  lambda: [dict(Raffle=[]), dict(Raffle=[[7]]), dict(Raffle=[[-1], [2], [2]])] + many(lambda n: dict(Raffle=[[r(1, n)] for _ in range(n)]), 6, 20, 60))

E("top-orderer", "The Keenest Customer", "sql-aggregate", "group-rows", "easy", "customer-placing-the-largest-number-of-orders",
  [T("Meal", "order_id int, guest_id int", "`order_id` is unique. Exactly one guest has the most orders.")], "guest_id",
  "Return the `guest_id` of the guest with the most orders. The data always has exactly one such guest.",
  "SELECT guest_id\nFROM Meal\nGROUP BY guest_id\nORDER BY COUNT(*) DESC\nLIMIT 1;", "WITH c AS (SELECT guest_id, COUNT(*) AS n FROM Meal GROUP BY guest_id) SELECT guest_id FROM c WHERE n = (SELECT MAX(n) FROM c)",
  [((" DESC", ""), "wrong_order"), ("SELECT MAX(guest_id) FROM Meal", "misread")],
  ["What do you have to count?", "Sort the groups by their size.", "Group by guest, sort by the number of rows from large to small, and keep the first row with LIMIT 1."],
  [dict(Meal=[[1, 4], [2, 6], [3, 4], [4, 9]])], ["Guest 4 has two orders."],
  lambda: [dict(Meal=[[1, 9]])] + many(lambda n: (lambda rows: dict(Meal=rows + [[len(rows) + i, 4] for i in range(1, n)]))([[i, pick(1, 2, 3, 4, 5, 6)] for i in range(1, n)]), 4, 8, 15, 25, 40))

E("daily-stall-report", "Daily Stall Report", "sql-aggregate", "group-rows", "easy", "daily-leads-and-partners",
  [T("Sample", "day, stall, seller_id int, taster_id int", "Rows can repeat.")], "day, stall, sellers, tasters",
  "For each `day` and `stall`, return the number of different sellers as `sellers` and of different tasters as `tasters`.",
  "SELECT day, stall,\n       COUNT(DISTINCT seller_id) AS sellers,\n       COUNT(DISTINCT taster_id) AS tasters\nFROM Sample\nGROUP BY day, stall;",
  "SELECT a.day, a.stall, a.n, b.n FROM (SELECT day, stall, COUNT(*) AS n FROM (SELECT DISTINCT day, stall, seller_id FROM Sample) GROUP BY day, stall) a JOIN (SELECT day, stall, COUNT(*) AS n FROM (SELECT DISTINCT day, stall, taster_id FROM Sample) GROUP BY day, stall) b USING (day, stall)",
  [(("COUNT(DISTINCT taster_id)", "COUNT(taster_id)"), "wrong_duplicates"), (("GROUP BY day, stall", "GROUP BY day"), "wrong_group")],
  ["What does one row of the answer stand for?", "A group can be made from two columns.", "Group by day and stall together. Count the different values of each of the other two columns."],
  [dict(Sample=[['2026-05-01', 'jam', 4, 9], ['2026-05-01', 'jam', 4, 8], ['2026-05-01', 'jam', 5, 9], ['2026-05-02', 'tea', 5, 8]])], [""],
  lambda: [dict(Sample=[]), dict(Sample=[[day(1), "a", 1, 1]] * 3)] + many(lambda n: dict(Sample=[[day(r(0, 3)), pick("jam", "nuts", "tea"), r(0, 4), r(0, 5)] for _ in range(n)]), 9, 20, 40, 60))

E("time-in-the-pool", "Time in the Pool", "sql-aggregate", "group-rows", "easy", "find-total-time-spent-by-each-employee",
  [T("Swim", "swimmer_id int, day, minute_in int, minute_out int", "`swimmer_id`, `day` and `minute_in` together are unique. A swimmer can go in several times a day, and `minute_out` is larger than `minute_in`.")], "day, swimmer_id, minutes",
  "Return for each `day` and `swimmer_id` the minutes of all visits added up, as `minutes`.",
  "SELECT day, swimmer_id, SUM(minute_out - minute_in) AS minutes\nFROM Swim\nGROUP BY day, swimmer_id;", "SELECT day, swimmer_id, SUM(minute_out) - SUM(minute_in) FROM Swim GROUP BY swimmer_id, day",
  [(("SUM(minute_out - minute_in)", "MAX(minute_out) - MIN(minute_in)"), "misread"), (("GROUP BY day, swimmer_id", "GROUP BY swimmer_id"), "wrong_group")],
  ["Does the break between two swims count?", "Work out each stay first, then add them up.", "Subtract the two minutes in every row and sum this over each group of day and swimmer."],
  [dict(Swim=[[3, '2026-06-05', 10, 35], [3, '2026-06-05', 90, 120], [3, '2026-06-07', 5, 25], [8, '2026-06-05', 20, 80]])], ["Swimmer 3 on the first day: 25 + 30."],
  lambda: [dict(Swim=[]), dict(Swim=[[1, day(0), 0, 1]])] + many(lambda n: dict(Swim=uniq([(lambda a: [r(1, 4), day(r(0, 3)), a, a + r(1, 90)])(r(0, 900)) for _ in range(n)], 0, 1, 2)), 8, 20, 40, 60))

E("search-quality", "Search Quality", "sql-aggregate", "conditional-counting", "easy", "queries-quality-and-percentage",
  [T("Lookup", "word, result, place int, stars int", "Rows can repeat. `place` starts at 1 and `stars` goes from 1 to 5.")], "word, quality, poor_percent",
  "For each searched `word` return:\n\n- `quality`: the average of `stars` divided by `place`,\n- `poor_percent`: the percentage of rows with fewer than 3 stars.\n\nRound both to 2 digits after the point.",
  "SELECT word,\n       ROUND(AVG(stars * 1.0 / place), 2) AS quality,\n       ROUND(AVG(stars < 3) * 100, 2) AS poor_percent\nFROM Lookup\nGROUP BY word;",
  "SELECT word, ROUND(SUM(CAST(stars AS REAL) / place) / COUNT(*), 2), ROUND(100.0 * COUNT(CASE WHEN stars < 3 THEN 1 END) / COUNT(*), 2) FROM Lookup GROUP BY word",
  [(("stars * 1.0 / place", "stars / place"), "python_slip"), (("stars < 3", "stars <= 3"), "off_by_one")],
  ["How can you count only some rows of a group?", "A condition gives 1 or 0, and its average is a share.", "Group by word. Average the ratio, with 1.0 to avoid whole-number division. For the share, average the condition `stars < 3` and multiply by 100. In other databases write CASE WHEN ... THEN 1 ELSE 0 END."],
  [dict(Lookup=[['pie', 'a', 1, 4], ['pie', 'b', 4, 2], ['tea', 'c', 2, 3], ['tea', 'd', 2, 5]])], ["One of two pie rows is poor."],
  lambda: [dict(Lookup=[]), dict(Lookup=[["x", "y", 1, 3]]), dict(Lookup=[["x", "y", 2, 1]] * 2)] + many(lambda n: dict(Lookup=[[pick("cat", "dog", "owl"), name(i), r(1, 9), r(1, 5)] for i in range(n)]), 8, 20, 50))

E("card-trader-profit", "Card Trader Profit", "sql-aggregate", "conditional-counting", "medium", "capital-gainloss",
  [T("Trade", "card, action, step int, price int", "`card` and `step` together are unique. `action` is 'buy' or 'sell'. Every sale follows a purchase of the same card.")], "card, profit",
  "A trader buys and sells cards one at a time. Return each `card` with its total `profit`: all sale prices minus all purchase prices. It can be negative.",
  "SELECT card, SUM(CASE WHEN action = 'sell' THEN price ELSE -price END) AS profit\nFROM Trade\nGROUP BY card;",
  "SELECT card, TOTAL(price) FILTER (WHERE action = 'sell') - TOTAL(price) FILTER (WHERE action = 'buy') FROM Trade GROUP BY card",
  [(("action = 'sell'", "action = 'buy'"), "misread"), (("ELSE -price", "ELSE 0"), "misread")],
  ["Which rows should be added and which taken away?", "Give each row a sign before you add up.", "Inside SUM, use CASE: the price for a sale, minus the price for a purchase. Group by card."],
  [dict(Trade=[['Phoenix', 'buy', 1, 120], ['Phoenix', 'sell', 4, 200], ['Golem', 'buy', 2, 75], ['Golem', 'sell', 3, 60]])], ["Golem lost 15."],
  lambda: [dict(Trade=[]), dict(Trade=[["A", "buy", 1, 5], ["A", "sell", 2, 5]])] + many(lambda n: dict(Trade=[[c, a, 2 * k + (a == "sell"), r(1, 99)] for c in "ABCDE"[:r(2, 5)] for k in range(n) for a in ("buy", "sell")]), 1, 2, 4, 6))

E("menu-of-the-day", "Menu of the Day", "sql-aggregate", "group-rows", "easy", "group-sold-products-by-the-date",
  [T("Dish", "day, dish", "Rows can repeat, because a dish can be sold often.")], "day, amount, dishes",
  "For each `day` return the number of different dishes sold as `amount`, and their names as one text `dishes`: in dictionary order, joined by a comma without spaces. Sort by `day`.",
  "SELECT day, COUNT(DISTINCT dish) AS amount, GROUP_CONCAT(DISTINCT dish ORDER BY dish) AS dishes\nFROM Dish\nGROUP BY day\nORDER BY day;",
  "SELECT day, COUNT(*), GROUP_CONCAT(dish, ',') FROM (SELECT DISTINCT day, dish FROM Dish ORDER BY day, dish) GROUP BY day ORDER BY day",
  [(("GROUP_CONCAT(DISTINCT dish ORDER BY dish)", "GROUP_CONCAT(dish ORDER BY dish)"), "wrong_duplicates"), (("COUNT(DISTINCT dish)", "COUNT(dish)"), "wrong_duplicates")],
  ["What should happen if soup was sold twice on one day?", "A group can also be joined into one text.", "Group by day. Count different dishes. `GROUP_CONCAT(DISTINCT dish ORDER BY dish)` joins the different names in order. In PostgreSQL this is `STRING_AGG`."],
  [dict(Dish=[['2026-07-11', 'rice'], ['2026-07-12', 'salad'], ['2026-07-11', 'curry'], ['2026-07-11', 'rice']])], [""],
  lambda: [dict(Dish=[]), dict(Dish=[[day(1), "pie"]] * 2)] + many(lambda n: dict(Dish=[[day(r(0, 5)), pick("pie", "soup", "bread", "stew", "rice", "fish")] for _ in range(n)]), 8, 20, 40, 60), compare="rows_in_order")

E("share-of-members-in-race", "Share of Members in Each Race", "sql-aggregate", "conditional-counting", "easy", "percentage-of-users-attended-a-contest",
  [T("Member", "id int, name", "`id` is unique. There is at least one member."), T("Entry", "race_id int, member_id int", "Both columns together are unique.")], "race_id, percent",
  "For each `race_id` in `Entry` return the percentage of all members who entered it, as `percent`, rounded to 2 digits after the point. Sort by `percent` from high to low, and equal ones by `race_id` from low to high.",
  "SELECT race_id, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Member), 2) AS percent\nFROM Entry\nGROUP BY race_id\nORDER BY percent DESC, race_id;",
  "WITH m AS (SELECT COUNT(*) AS total FROM Member) SELECT race_id, ROUND(100.0 * COUNT(member_id) / MAX(total), 2) AS p FROM Entry CROSS JOIN m GROUP BY race_id ORDER BY p DESC, race_id ASC",
  [(("* 100.0", "* 100"), "python_slip"), ((", race_id;", ", race_id DESC;"), "wrong_order")],
  ["Which number is the same for all races?", "Divide the size of each group by the number of all members.", "Count the rows per race. A small query in brackets gives the number of members. Multiply by 100.0, not 100, so the digits after the point survive. Sort by two columns."],
  [dict(Member=[[1, 'Ann'], [4, 'Bo'], [9, 'Cy']], Entry=[[31, 1], [31, 4], [32, 9], [33, 1], [33, 4], [33, 9]])], ["Race 33 has all three members."],
  lambda: [dict(Member=[[1, "A"]], Entry=[]), dict(Member=[[1, "A"], [2, "B"]], Entry=[[5, 1], [4, 2]])] + many(lambda n: dict(Member=[[i, name(i)] for i in range(n)], Entry=uniq([[r(1, 6), r(0, n - 1)] for _ in range(3 * n)])), 3, 6, 9, 17), compare="rows_in_order")

E("largest-choirs", "The Largest Projects", "sql-aggregate", "filter-groups", "easy", "project-employees-ii",
  [T("Helper", "project_id int, person_id int", "Both columns together are unique.")], "project_id",
  "Return the `project_id` of the project with the most helpers. If several share the first place, return all of them.",
  "SELECT project_id\nFROM Helper\nGROUP BY project_id\nHAVING COUNT(*) = (\n    SELECT COUNT(*)\n    FROM Helper\n    GROUP BY project_id\n    ORDER BY COUNT(*) DESC\n    LIMIT 1\n);",
  "SELECT project_id FROM (SELECT project_id, RANK() OVER (ORDER BY COUNT(*) DESC) AS place FROM Helper GROUP BY project_id) WHERE place = 1",
  [("SELECT project_id FROM Helper GROUP BY project_id ORDER BY COUNT(*) DESC, project_id LIMIT 1", "wrong_order")],
  ["Is LIMIT 1 enough if two projects are equally large?", "Find the largest size first, then all projects of that size.", "One query finds the highest count. The main query groups again and keeps, with HAVING, every group whose count equals it."],
  [dict(Helper=[[1, 3], [2, 1], [2, 3], [4, 2], [4, 5]])], ["Projects 2 and 4 have two helpers each."],
  lambda: [dict(Helper=[]), dict(Helper=[[5, 5]]), dict(Helper=[[1, 1], [2, 2]])] + many(lambda n: dict(Helper=uniq([[r(1, 5), r(1, 7)] for _ in range(n)])), 6, 15, 30, 60))

E("latest-login-this-year", "Latest Login of the Year", "sql-aggregate", "group-rows", "easy", "the-latest-login-in-2020",
  [T("Login", "user_id int, at", "Both columns together are unique. `at` looks like `2026-06-30 15:06:07`.")], "user_id, last_login",
  "For each user who logged in during 2026, return `user_id` and the time of the last login in that year as `last_login`. Leave out users without a login in 2026.",
  "SELECT user_id, MAX(at) AS last_login\nFROM Login\nWHERE at >= '2026-01-01' AND at < '2027-01-01'\nGROUP BY user_id;", "SELECT user_id, MAX(at) FROM Login WHERE strftime('%Y', at) = '2026' GROUP BY user_id",
  [("SELECT user_id, MAX(at) FROM Login GROUP BY user_id HAVING MAX(at) LIKE '2026%'", "misread"), (("at < '2027-01-01'", "at <= '2026-12-31'"), "off_by_one")],
  ["A user logged in during 2026 and again in 2027. Which row do you want?", "Remove other years before you group.", "Filter the rows of 2026 with WHERE and then take the largest time per user. Use `< '2027-01-01'`, because `<= '2026-12-31'` would drop everything on the last day after midnight."],
  [dict(Login=[[4, '2026-05-12 08:30:00'], [4, '2026-09-03 19:45:10'], [4, '2025-12-31 23:59:59'], [7, '2027-01-02 06:00:00'], [9, '2026-02-14 12:00:00']])], ["User 7 has no login in 2026."],
  lambda: [dict(Login=[]), dict(Login=[[1, "2026-12-31 23:59:59"], [2, "2026-01-01 00:00:00"], [3, "2027-01-01 00:00:00"]])] + many(lambda n: dict(Login=uniq([[r(1, 9), day(r(0, 1000), "2025-06-01") + f" {r(0, 23):02}:{r(0, 59):02}:00"] for _ in range(n)])), 8, 20, 40, 60))

# Joins
E("average-basket-price", "Average Price Sold", "sql-joins", "left-join", "easy", "average-selling-price",
  [T("Price", "fruit_id int, from_day, to_day, price int", "The periods of one fruit never overlap. Both days belong to the period."), T("Sold", "fruit_id int, day, units int", "Rows can repeat. Each sale lies in a period of that fruit.")], "fruit_id, average",
  "The price of a fruit changes over time. Return for each `fruit_id` in `Price` the average price per unit sold as `average`: total money divided by total units, rounded to 2 digits after the point. A fruit that was never sold gets 0.",
  "SELECT p.fruit_id,\n       COALESCE(ROUND(SUM(p.price * s.units) * 1.0 / SUM(s.units), 2), 0) AS average\nFROM Price p\nLEFT JOIN Sold s\n  ON s.fruit_id = p.fruit_id AND s.day BETWEEN p.from_day AND p.to_day\nGROUP BY p.fruit_id;",
  "SELECT DISTINCT fruit_id, COALESCE((SELECT ROUND(1.0 * SUM(s.units * (SELECT q.price FROM Price q WHERE q.fruit_id = s.fruit_id AND s.day >= q.from_day AND s.day <= q.to_day)) / SUM(s.units), 2) FROM Sold s WHERE s.fruit_id = p.fruit_id), 0) FROM Price p",
  [(("LEFT JOIN", "JOIN"), "wrong_join"), (("SUM(p.price * s.units) * 1.0 / SUM(s.units)", "AVG(p.price)"), "misread"), ((" AND s.day BETWEEN p.from_day AND p.to_day", ""), "wrong_join")],
  ["Which price belongs to a sale on a given day?", "Join on the fruit and on the period at the same time.", "The ON part can hold a BETWEEN for the day. Sum price times units and divide by the units. Use LEFT JOIN and COALESCE so that unsold fruits show 0."],
  [dict(Price=[[1, '2026-04-01', '2026-04-10', 3], [1, '2026-04-11', '2026-04-30', 6], [2, '2026-04-01', '2026-04-30', 8], [3, '2026-04-05', '2026-04-20', 9]], Sold=[[1, '2026-04-02', 30], [1, '2026-04-15', 10], [2, '2026-04-09', 50]])], ["Fruit 1: (30 · 3 + 10 · 6) / 40."],
  lambda: [dict(Price=[], Sold=[]), dict(Price=[[1, day(0), day(0), 4]], Sold=[[1, day(0), 3], [1, day(0), 3]])] + many(lambda n: dict(Price=[[f, day(30 * k), day(30 * k + 29), r(1, 50)] for f in range(1, n) for k in range(3)], Sold=[[r(1, max(1, n - 2)), day(pick(0, 29, 30, 59, r(0, 89))), r(1, 40)] for _ in range(3 * n)]), 3, 4, 7, 14))

E("rich-piggy-banks", "Rich Piggy Banks", "sql-joins", "inner-join", "easy", "bank-account-summary-ii",
  [T("Child", "piggy int, name", "`piggy` is unique, and so is `name`."), T("Coin", "id int, piggy int, amount int", "`id` is unique. `amount` is positive when money goes in and negative when it comes out.")], "name, balance",
  "The balance of a piggy bank is the sum of all its amounts. Return `name` and `balance` of all children with a balance above 1000.",
  "SELECT c.name, SUM(m.amount) AS balance\nFROM Child c\nJOIN Coin m ON m.piggy = c.piggy\nGROUP BY c.piggy, c.name\nHAVING SUM(m.amount) > 1000;",
  "SELECT name, b FROM Child JOIN (SELECT piggy, SUM(amount) AS b FROM Coin GROUP BY piggy) USING (piggy) WHERE b > 1000",
  [(("HAVING SUM(m.amount) > 1000", "HAVING SUM(m.amount) >= 1000"), "off_by_one"), ("SELECT c.name, SUM(m.amount) FROM Child c JOIN Coin m ON m.piggy = c.piggy WHERE m.amount > 1000 GROUP BY c.piggy, c.name", "wrong_group")],
  ["Where are the names, and where are the amounts?", "Join both tables, then add up per child.", "Join on the piggy bank, group by child, and sum the amounts. The limit is about the sum, so it goes in HAVING."],
  [dict(Child=[[1, "Ann"], [2, "Bo"]], Coin=[[1, 1, 700], [2, 1, 700], [3, 1, -300], [4, 2, 1000]])], ["Bo has exactly 1000, which is not above it."],
  lambda: [dict(Child=[], Coin=[]), dict(Child=[[1, "A"]], Coin=[]), dict(Child=[[1, "A"]], Coin=[[1, 1, 1001]])] + many(lambda n: dict(Child=[[i, name(i)] for i in range(n)], Coin=[[k, r(0, n - 1), r(-300, 900)] for k in range(5 * n)]), 3, 6, 12))

E("orders-in-the-year", "Orders This Year", "sql-joins", "left-join", "medium", "market-analysis-i",
  [T("Reader", "id int, joined", "`id` is unique."), T("BookOrder", "id int, day, reader_id int", "`id` is unique.")], "id, joined, orders",
  "Return for every reader the `id`, the day they `joined`, and the number of books ordered during 2026 as `orders`. Readers without such an order are listed with 0.",
  "SELECT r.id, r.joined, COUNT(o.id) AS orders\nFROM Reader r\nLEFT JOIN BookOrder o\n  ON o.reader_id = r.id AND o.day BETWEEN '2026-01-01' AND '2026-12-31'\nGROUP BY r.id, r.joined;",
  "SELECT id, joined, (SELECT COUNT(*) FROM BookOrder o WHERE o.reader_id = r.id AND substr(o.day, 1, 4) = '2026') FROM Reader r",
  [((" AND o.day BETWEEN '2026-01-01' AND '2026-12-31'\n", "\nWHERE o.day BETWEEN '2026-01-01' AND '2026-12-31'\n"), "wrong_join"), (("COUNT(o.id)", "COUNT(*)"), "missed_null")],
  ["What happens to a reader without orders if you filter with WHERE?", "The condition on the year belongs to the join.", "Use LEFT JOIN with the year inside ON. Then readers without a match stay, with NULL. `COUNT(o.id)` does not count NULL, so it gives 0."],
  [dict(Reader=[[3, '2024-05-06'], [5, '2025-11-20'], [8, '2026-03-02']], BookOrder=[[1, '2026-04-01', 8], [2, '2025-12-30', 5], [3, '2026-04-09', 3], [4, '2026-07-15', 8]])], ["Reader 5 ordered only in 2025."],
  lambda: [dict(Reader=[], BookOrder=[]), dict(Reader=[[1, "2026-01-01"]], BookOrder=[]), dict(Reader=[[1, "2026-01-01"]], BookOrder=[[1, "2026-12-31", 1], [2, "2026-01-01", 1], [3, "2027-01-01", 1]])] + many(lambda n: dict(Reader=[[i, day(i)] for i in range(n)], BookOrder=[[k, day(r(0, 900), "2025-06-01"), r(0, n - 1)] for k in range(2 * n)]), 4, 10, 25))

E("longest-hikers", "The Longest Hikers", "sql-joins", "left-join", "easy", "top-travellers",
  [T("Hiker", "id int, name", "`id` is unique. Two hikers can have the same name."), T("Hike", "id int, hiker_id int, distance int", "`id` is unique.")], "name, total",
  "Return for each hiker the `name` and the `total` distance of all hikes, 0 if there is none. Sort by `total` from high to low, and equal ones by `name` in dictionary order.",
  "SELECT h.name, COALESCE(SUM(k.distance), 0) AS total\nFROM Hiker h\nLEFT JOIN Hike k ON k.hiker_id = h.id\nGROUP BY h.id, h.name\nORDER BY total DESC, h.name;",
  "SELECT name, (SELECT TOTAL(distance) FROM Hike WHERE hiker_id = h.id) AS t FROM Hiker h ORDER BY t DESC, name",
  [(("GROUP BY h.id, h.name", "GROUP BY h.name"), "wrong_group"), (("COALESCE(SUM(k.distance), 0)", "SUM(k.distance)"), "missed_null"), (("LEFT JOIN", "JOIN"), "wrong_join")],
  ["What if two hikers are both called Ann?", "Group by the id, not only by the name.", "LEFT JOIN keeps hikers without hikes, and COALESCE turns their NULL into 0. Sort by two columns."],
  [dict(Hiker=[[1, "Ann"], [2, "Bo"], [3, "Ann"], [4, "Cy"]], Hike=[[1, 1, 120], [2, 2, 300], [3, 1, 30], [4, 3, 90]])], ["There are two different Anns."],
  lambda: [dict(Hiker=[], Hike=[]), dict(Hiker=[[2, "B"], [1, "A"]], Hike=[])] + many(lambda n: dict(Hiker=[[i, name(r(0, n))] for i in range(n)], Hike=[[k, r(0, n), r(1, 9)] for k in range(2 * n)]), 3, 8, 15, 25), compare="rows_in_order")

E("space-in-the-barn", "Space in the Barn", "sql-joins", "inner-join", "easy", "warehouse-manager",
  [T("Stock", "barn, crate_id int, units int", "`barn` and `crate_id` together are unique."), T("Crate", "id int, width int, length int, height int", "`id` is unique.")], "barn, volume",
  "Every unit in stock takes width × length × height of its crate. Return each `barn` with the `volume` of everything in it.",
  "SELECT s.barn, SUM(s.units * c.width * c.length * c.height) AS volume\nFROM Stock s\nJOIN Crate c ON c.id = s.crate_id\nGROUP BY s.barn;",
  "WITH v AS (SELECT id, width * length * height AS one FROM Crate) SELECT barn, SUM(units * (SELECT one FROM v WHERE id = crate_id)) FROM Stock GROUP BY barn",
  [(("s.units * ", ""), "misread"), (("GROUP BY s.barn", "GROUP BY s.barn, s.crate_id"), "wrong_group")],
  ["What do you need to know about one row of `Stock`?", "Get the size of the crate by a join, then add up per barn.", "Join both tables on the crate. Each row gives units times width times length times height. Sum this for each barn."],
  [dict(Stock=[['East', 1, 3], ['East', 2, 5], ['West', 2, 8]], Crate=[[1, 2, 6, 10], [2, 4, 5, 3]])], ["East: 360 + 5 · 60."],
  lambda: [dict(Stock=[], Crate=[]), dict(Stock=[["A", 1, 0]], Crate=[[1, 2, 3, 4]])] + many(lambda n: dict(Stock=uniq([[pick("East", "West", "Hill"), r(1, n), r(1, 9)] for _ in range(2 * n)], 0, 1), Crate=[[i, r(1, 9), r(1, 9), r(1, 9)] for i in range(1, n + 1)]), 3, 6, 12, 25))

E("pupils-per-club", "Pupils per Club", "sql-joins", "left-join", "medium", "count-student-number-in-departments",
  [T("Club", "id int, title", "`id` is unique."), T("Pupil", "id int, name, club_id int", "`id` is unique. `club_id` is always a club in `Club`.")], "title, pupils",
  "Return for each club its `title` and number of `pupils`, also if it is 0. Sort by `pupils` from high to low, and equal ones by `title` in dictionary order. All titles are different.",
  "SELECT c.title, COUNT(p.id) AS pupils\nFROM Club c\nLEFT JOIN Pupil p ON p.club_id = c.id\nGROUP BY c.id, c.title\nORDER BY pupils DESC, c.title;",
  "SELECT title, (SELECT COUNT(*) FROM Pupil WHERE club_id = c.id) AS n FROM Club c ORDER BY n DESC, title",
  [(("COUNT(p.id)", "COUNT(*)"), "missed_null"), (("LEFT JOIN", "JOIN"), "wrong_join")],
  ["Which clubs would a normal JOIN lose?", "Start from the clubs and keep those without pupils.", "LEFT JOIN from Club to Pupil. Count a column of Pupil, because `COUNT(*)` would count the empty row of a club without pupils as 1."],
  [dict(Club=[[1, 'Chess'], [2, 'Choir'], [3, 'Sewing']], Pupil=[[1, 'Ida', 2], [2, 'Max', 2], [3, 'Eli', 1], [4, 'Zoe', 2]])], ["Nobody is in Sewing."],
  lambda: [dict(Club=[], Pupil=[]), dict(Club=[[1, "B"], [2, "A"]], Pupil=[])] + many(lambda n: dict(Club=[[i, name(i)] for i in random.sample(range(n), n)], Pupil=[[k, name(k), r(0, n - 1)] for k in range(2 * n)]), 3, 6, 12, 20), compare="rows_in_order")

E("only-sold-in-spring", "Only Sold in Spring", "sql-joins", "anti-join", "easy", "sales-analysis-iii",
  [T("Toy", "id int, name", "`id` is unique."), T("ToySale", "toy_id int, day, price int", "Rows can repeat.")], "id, name",
  "Return `id` and `name` of the toys that were sold in the first quarter of 2026 (1 January to 31 March, both included) and at no other time. Toys that were never sold do not belong in the answer.",
  "SELECT t.id, t.name\nFROM Toy t\nJOIN ToySale s ON s.toy_id = t.id\nGROUP BY t.id, t.name\nHAVING MIN(s.day) >= '2026-01-01' AND MAX(s.day) <= '2026-03-31';",
  "SELECT id, name FROM Toy WHERE id IN (SELECT toy_id FROM ToySale) AND NOT EXISTS (SELECT 1 FROM ToySale WHERE toy_id = Toy.id AND (day < '2026-01-01' OR day > '2026-03-31'))",
  [("SELECT DISTINCT t.id, t.name FROM Toy t JOIN ToySale s ON s.toy_id = t.id WHERE s.day BETWEEN '2026-01-01' AND '2026-03-31'", "misread"), ("SELECT id, name FROM Toy WHERE id NOT IN (SELECT toy_id FROM ToySale WHERE day < '2026-01-01' OR day > '2026-03-31')", "missed_empty")],
  ["A toy was sold in February and in May. Does it count?", "Look at all sales of a toy together: the earliest and the latest.", "Join and group by toy. If the smallest and the largest day both lie in the quarter, so do all others. The join leaves out toys without sales."],
  [dict(Toy=[[1, "Kite"], [2, "Yoyo"], [3, "Drum"]], ToySale=[[1, "2026-01-21", 9], [2, "2026-02-17", 5], [2, "2026-06-02", 5]])], ["The yoyo was also sold in June, the drum never."],
  lambda: [dict(Toy=[], ToySale=[]), dict(Toy=[[1, "A"], [2, "B"], [3, "C"]], ToySale=[[1, "2026-01-01", 1], [1, "2026-03-31", 1], [2, "2025-12-31", 1], [3, "2026-04-01", 1]])] + many(lambda n: dict(Toy=[[i, name(i)] for i in range(n)], ToySale=[[r(0, n - 1), day(pick(r(0, 89), r(0, 89), r(0, 89), r(-60, 200))), r(1, 9)] for _ in range(2 * n)]), 4, 10, 25))

# Text and dates
E("too-long-postcards", "Too Long for a Postcard", "sql-dates-text", "text-work", "easy", "invalid-tweets",
  [T("Postcard", "id int, words", "`id` is unique.")], "id",
  "A postcard has room for 15 characters. Return the `id` of every postcard whose `words` have more than 15 characters, spaces included.",
  "SELECT id\nFROM Postcard\nWHERE LENGTH(words) > 15;", "SELECT id FROM Postcard WHERE words LIKE '________________%'",
  [(("> 15", ">= 15"), "off_by_one")],
  ["Which function counts the characters of a text?", "Compare the length with 15.", "`LENGTH(words)` gives the number of characters. Use it in WHERE. Exactly 15 still fits."],
  [dict(Postcard=[[1, "Wish you were here"], [2, "Hello from Rome"]])], ["The second one has exactly 15."],
  lambda: [dict(Postcard=[]), dict(Postcard=[[1, ""], [2, "x" * 16]])] + many(lambda n: dict(Postcard=[[i, ("ab c" * 6)[:r(10, 20)]] for i in range(n)]), 5, 12, 30, 60))

E("tidy-name-cards", "Tidy Name Cards", "sql-dates-text", "text-work", "easy", "fix-names-in-a-table",
  [T("Card", "id int, name", "`id` is unique. Names hold only letters and have at least one.")], "id, name",
  "Names were typed with mixed letters, such as `aLICE`. Return `id` and `name` with only the first letter as a capital and the rest small. Sort by `id`.",
  "SELECT id, UPPER(SUBSTR(name, 1, 1)) || LOWER(SUBSTR(name, 2)) AS name\nFROM Card\nORDER BY id;", "SELECT id, REPLACE(UPPER(SUBSTR(name, 1, 1)) || ' ' || LOWER(SUBSTR(name, 2, 100)), ' ', '') FROM Card ORDER BY id",
  [(("SUBSTR(name, 2)", "SUBSTR(name, 1)"), "off_by_one"), (("LOWER(SUBSTR(name, 2))", "SUBSTR(name, 2)"), "misread")],
  ["Which two parts of the name do you treat differently?", "Cut the name after its first letter and join it again.", "`SUBSTR(name, 1, 1)` is the first letter and `SUBSTR(name, 2)` the rest, because counting starts at 1. Change each part and join them with `||`. MySQL uses CONCAT instead."],
  [dict(Card=[[7, 'mIA'], [3, 'tOM']])], [""],
  lambda: [dict(Card=[]), dict(Card=[[1, "x"]])] + many(lambda n: dict(Card=[[i, "".join(pick(c.upper(), c.lower()) for c in NAMES[i % 26])] for i in random.sample(range(n), n)]), 4, 12, 26, 50), compare="rows_in_order")

E("nut-warning", "Nut Warning", "sql-dates-text", "text-work", "easy", "patients-with-a-condition",
  [T("Guest", "id int, name, notes", "`id` is unique. `notes` holds codes separated by single spaces, and can be empty.")], "id, name, notes",
  "Codes that begin with `NUT1` stand for a strong nut allergy, for example `NUT1` or `NUT107`. Return all columns of the guests who have at least one such code. A code like `DONUT1` does not count.",
  "SELECT id, name, notes\nFROM Guest\nWHERE notes LIKE 'NUT1%' OR notes LIKE '% NUT1%';", "SELECT id, name, notes FROM Guest WHERE instr(' ' || notes, ' NUT1') > 0",
  [("SELECT id, name, notes FROM Guest WHERE notes LIKE '%NUT1%'", "misread"), ((" OR notes LIKE '% NUT1%'", ""), "misread")],
  ["At which places in the text can a code begin?", "A code begins at the start of the text or after a space.", "Use LIKE twice: once for a text that starts with the code, once for a space followed by the code. `%` stands for anything."],
  [dict(Guest=[[1, "Ann", "MILK5 EGG"], [2, "Bo", ""], [3, "Cy", "NUT100 MILK5"], [4, "Dee", "EGG NUT1"], [5, "Eli", "DONUT1"]])], ["Eli's code contains NUT1, but does not begin with it."],
  lambda: [dict(Guest=[]), dict(Guest=[[1, "A", "NUT2 NUT1"], [2, "B", "NUT21"]])] + many(lambda n: dict(Guest=[[i, name(i), " ".join(pick("NUT1", "NUT12", "NUT2", "DONUT1", "EGG", "MILK5", "XNUT1") for _ in range(r(0, 3)))] for i in range(n)]), 6, 20, 40, 60))

E("proper-mail-addresses", "Proper Mail Addresses", "sql-dates-text", "text-work", "medium", "find-users-with-valid-e-mails",
  [T("Subscriber", "id int, name, mail", "`id` is unique. `mail` is never NULL.")], "id, name, mail",
  "A mail address is proper if it ends in `@post.com`, exactly like that in small letters, and the part before it begins with a letter (a to z, small or capital) and otherwise holds only letters, digits, `_`, `.` and `-`. Return all columns of subscribers with a proper address.",
  "SELECT id, name, mail\nFROM Subscriber\nWHERE mail GLOB '[a-zA-Z]*@post.com'\n  AND SUBSTR(mail, 1, LENGTH(mail) - 9) NOT GLOB '*[^a-zA-Z0-9_.-]*';",
  "WITH s AS (SELECT *, substr(mail, 1, length(mail) - 9) AS front FROM Subscriber WHERE substr(mail, -9) = '@post.com' AND length(mail) > 9) SELECT id, name, mail FROM s WHERE substr(front, 1, 1) GLOB '[A-Za-z]' AND trim(lower(front), 'abcdefghijklmnopqrstuvwxyz0123456789_.-') = ''",
  [("SELECT id, name, mail FROM Subscriber WHERE mail LIKE '%@post.com'", "misread"), (("GLOB '[a-zA-Z]*@post.com'", "GLOB '*@post.com'"), "misread")],
  ["Which three rules must hold?", "Check the end, the first character, and that no forbidden character is left.", "SQLite has GLOB, where `[a-z]` stands for one character of a set and `*` for anything. Check that the address starts with a letter and has the right end. Then cut off the end and make sure no character outside the allowed set appears. Other databases use REGEXP."],
  [dict(Subscriber=[[1, "Ann", "ann@post.com"], [2, "Bo", "bo2026"], [3, "Cy", "cy.b-c_1@post.com"], [4, "Dee", ".dee@post.com"], [5, "Eli", "eli#1@post.com"], [6, "Fay", "fay@postacom"]])], ["Only 1 and 3 keep all rules."],
  lambda: [dict(Subscriber=[]), dict(Subscriber=[[1, "A", "@post.com"], [2, "B", "B@post.com"], [3, "C", "c@post.COM"], [4, "D", "d@post.com.org"], [5, "E", "e@@post.com"], [6, "F", "f g@post.com"]])] + many(lambda n: dict(Subscriber=[[i, name(i), pick("a", "Z", "1", "_", "q") + pick("b.c", "x y", "9-9", "", "k!", "m_m") + pick("@post.com", "@post.com", "@post.com", "@mail.com", "@post.con")] for i in range(n)]), 9, 25, 60, 90))

E("february-bestsellers", "February Bestsellers", "sql-dates-text", "date-work", "easy", "list-the-products-ordered-in-a-period",
  [T("Plant", "id int, name", "`id` is unique, and so is `name`."), T("PlantOrder", "plant_id int, day, units int", "Rows can repeat.")], "name, units",
  "Return the `name` of all plants of which at least 100 units were ordered in February 2026, with the total for that month as `units`.",
  "SELECT p.name, SUM(o.units) AS units\nFROM Plant p\nJOIN PlantOrder o ON o.plant_id = p.id\nWHERE o.day >= '2026-02-01' AND o.day < '2026-03-01'\nGROUP BY p.id, p.name\nHAVING SUM(o.units) >= 100;",
  "SELECT name, t FROM Plant JOIN (SELECT plant_id, SUM(units) AS t FROM PlantOrder WHERE strftime('%Y-%m', day) = '2026-02' GROUP BY plant_id) ON plant_id = id WHERE t > 99",
  [(("WHERE o.day >= '2026-02-01' AND o.day < '2026-03-01'\n", ""), "misread"), ((">= 100", "> 100"), "off_by_one")],
  ["Which condition is about single orders, and which about the total?", "Filter the month before grouping and the total after it.", "WHERE keeps the orders of February. Use `< '2026-03-01'` so you need not know the last day. Then group by plant and keep totals of at least 100 with HAVING."],
  [dict(Plant=[[1, 'Ivy'], [2, 'Lily']], PlantOrder=[[2, '2026-02-03', 80], [2, '2026-02-21', 45], [1, '2026-02-14', 99], [1, '2026-03-02', 50]])], ["The ivy reaches only 99 in February."],
  lambda: [dict(Plant=[], PlantOrder=[]), dict(Plant=[[1, "A"], [2, "B"]], PlantOrder=[[1, "2026-02-01", 50], [1, "2026-02-28", 50], [2, "2026-01-31", 100], [2, "2025-02-10", 100]])] + many(lambda n: dict(Plant=[[i, name(i)] for i in range(n)], PlantOrder=[[r(0, n - 1), day(r(20, 70)), r(5, 70)] for _ in range(5 * n)]), 3, 6, 12, 18))

E("weather-in-november", "Weather in November", "sql-dates-text", "date-work", "easy", "weather-type-in-each-country",
  [T("Valley", "id int, name", "`id` is unique."), T("Reading", "valley_id int, day, degrees int", "`valley_id` and `day` together are unique.")], "name, weather",
  "For each valley with at least one reading in November 2026, look at the average of `degrees` in that month. Return `name` and `weather`: `Cold` if the average is at most 15, `Hot` if it is at least 25, otherwise `Warm`.",
  "SELECT v.name,\n       CASE WHEN AVG(r.degrees) <= 15 THEN 'Cold'\n            WHEN AVG(r.degrees) >= 25 THEN 'Hot'\n            ELSE 'Warm' END AS weather\nFROM Valley v\nJOIN Reading r ON r.valley_id = v.id\nWHERE r.day LIKE '2026-11-%'\nGROUP BY v.id, v.name;",
  "WITH a AS (SELECT valley_id, SUM(degrees) * 1.0 / COUNT(*) AS m FROM Reading WHERE day BETWEEN '2026-11-01' AND '2026-11-30' GROUP BY valley_id) SELECT name, iif(m >= 25, 'Hot', iif(m > 15, 'Warm', 'Cold')) FROM a JOIN Valley ON id = valley_id",
  [(("<= 15", "< 15"), "off_by_one"), (("WHERE r.day LIKE '2026-11-%'\n", ""), "misread")],
  ["Can CASE use an average?", "Group first. CASE then works on the average of each group.", "Join, keep November with WHERE, and group by valley. Put AVG inside CASE and test the limits in order."],
  [dict(Valley=[[1, 'Moor'], [2, 'Glen'], [3, 'Peak'], [4, 'Dale']], Reading=[[1, '2026-11-03', 10], [1, '2026-11-20', 20], [2, '2026-11-08', 26], [2, '2026-11-09', 24], [3, '2026-11-15', 18], [4, '2026-10-31', 30]])], ["Dale has no reading in November."],
  lambda: [dict(Valley=[], Reading=[]), dict(Valley=[[1, "A"], [2, "B"]], Reading=[[1, "2026-11-30", 25], [2, "2026-11-01", 14], [2, "2026-11-02", 17]])] + many(lambda n: dict(Valley=[[i, name(i)] for i in range(n)], Reading=uniq([[r(0, n - 1), day(r(0, 45), "2026-10-25"), r(8, 32)] for _ in range(4 * n)], 0, 1)), 4, 8, 15))

E("customers-per-month", "Customers per Month", "sql-dates-text", "date-work", "easy", "unique-orders-and-customers-per-month",
  [T("Parcel", "id int, day, customer_id int, value int", "`id` is unique.")], "month, parcels, customers",
  "Count only parcels with a `value` above 20. For each month with at least one of them return `month` (like `2026-09`), the number of `parcels` and the number of different `customers`.",
  "SELECT STRFTIME('%Y-%m', day) AS month,\n       COUNT(*) AS parcels,\n       COUNT(DISTINCT customer_id) AS customers\nFROM Parcel\nWHERE value > 20\nGROUP BY month;",
  "SELECT m, SUM(n), COUNT(*) FROM (SELECT SUBSTR(day, 1, 7) AS m, customer_id, COUNT(*) AS n FROM Parcel WHERE NOT value <= 20 GROUP BY m, customer_id) GROUP BY m",
  [(("'%Y-%m'", "'%m'"), "misread"), (("COUNT(DISTINCT customer_id)", "COUNT(customer_id)"), "wrong_duplicates")],
  ["How do you get the month from a full date?", "Turn each date into its month, then group by that.", "`STRFTIME('%Y-%m', day)` or `SUBSTR(day, 1, 7)` gives the month with the year. Filter the value first. Group by month and count rows and different customers. PostgreSQL uses TO_CHAR or DATE_TRUNC."],
  [dict(Parcel=[[1, '2026-04-03', 7, 50], [2, '2026-04-19', 7, 22], [3, '2026-05-02', 4, 20], [4, '2026-05-11', 9, 45], [5, '2026-05-30', 4, 60]])], ["The parcel worth exactly 20 does not count."],
  lambda: [dict(Parcel=[]), dict(Parcel=[[1, "2025-05-01", 1, 50], [2, "2026-05-01", 1, 50]])] + many(lambda n: dict(Parcel=[[i, day(r(0, 420), "2025-08-01"), r(1, 6), r(5, 60)] for i in range(n)]), 8, 20, 40, 60))

E("last-ride-of-each-bike", "Last Ride of Each Bike", "sql-dates-text", "date-work", "easy", "bikes-last-time-used",
  [T("Ride", "id int, bike, started, ended", "`id` is unique. Times look like `2026-03-25 11:30:00`. No two rides of a bike end at the same time.")], "bike, last_used",
  "Return for each `bike` the time its last ride `ended`, as `last_used`. Put the bike used most recently first, and equal times in dictionary order of `bike`.",
  "SELECT bike, MAX(ended) AS last_used\nFROM Ride\nGROUP BY bike\nORDER BY last_used DESC, bike;", "SELECT bike, ended FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY bike ORDER BY ended DESC) AS n FROM Ride) WHERE n = 1 ORDER BY ended DESC, bike",
  [(("MAX(ended)", "MAX(started)"), "misread"), ((" DESC, bike", ", bike"), "wrong_order")],
  ["Which of the two times decides?", "Take the latest end time of each bike.", "Times in this form sort correctly as text, so MAX finds the latest. Group by bike and sort by that time from new to old."],
  [dict(Ride=[[1, 'B12', '2026-08-01 09:00:00', '2026-08-01 09:40:00'], [2, 'B07', '2026-08-02 18:10:00', '2026-08-02 19:00:00'], [3, 'B12', '2026-08-02 07:30:00', '2026-08-02 08:05:00']])], [""],
  lambda: [dict(Ride=[]), dict(Ride=[[1, "B", "2026-01-01 00:00:00", "2026-01-01 01:00:00"], [2, "A", "2026-01-01 00:30:00", "2026-01-01 01:00:00"]])] + many(lambda n: dict(Ride=[[i, "W" + str(r(1, 6)), day(k) + " 10:00:00", day(k + r(0, 1)) + f" 1{i % 10}:{i % 60:02}:00"] for i, k in enumerate(random.sample(range(200), n))]), 6, 15, 30, 60), compare="rows_in_order")

E("calls-between-friends", "Calls Between Friends", "sql-aggregate", "group-rows", "medium", "number-of-calls-between-two-persons",
  [T("Call", "from_id int, to_id int, seconds int", "Rows can repeat. `from_id` and `to_id` are never equal.")], "person1, person2, calls, seconds",
  "For each pair of people who called each other, in either direction, return `person1`, `person2`, the number of `calls` and the total `seconds`. `person1` is always the smaller id.",
  "SELECT MIN(from_id, to_id) AS person1,\n       MAX(from_id, to_id) AS person2,\n       COUNT(*) AS calls,\n       SUM(seconds) AS seconds\nFROM Call\nGROUP BY person1, person2;",
  "SELECT a, b, COUNT(*), SUM(s) FROM (SELECT from_id AS a, to_id AS b, seconds AS s FROM Call WHERE from_id < to_id UNION ALL SELECT to_id, from_id, seconds FROM Call WHERE from_id > to_id) GROUP BY a, b",
  [("SELECT from_id, to_id, COUNT(*), SUM(seconds) FROM Call GROUP BY from_id, to_id", "wrong_group")],
  ["Are a call from 1 to 2 and one from 2 to 1 the same pair?", "Give every pair one fixed order before grouping.", "Put the smaller id first and the larger second. In SQLite, MIN and MAX with two arguments do this. Elsewhere use LEAST and GREATEST, or CASE. Then group by both."],
  [dict(Call=[[1, 2, 30], [2, 1, 45], [2, 3, 15], [4, 1, 60], [1, 4, 25]])], ["1 and 2 had two calls with 75 seconds."],
  lambda: [dict(Call=[]), dict(Call=[[9, 1, 5]])] + many(lambda n: dict(Call=[[*random.sample(range(1, 6), 2), r(1, 300)] for _ in range(n)]), 8, 20, 40, 60))

# Subqueries and steps
E("above-average-orders", "Orders Above Every Average", "sql-subqueries", "named-steps", "medium", "orders-with-maximum-quantity-above-average",
  [T("OrderLine", "order_id int, item_id int, units int", "`order_id` and `item_id` together are unique.")], "order_id",
  "The average of an order is its total `units` divided by its number of lines. An order is unbalanced if its largest line has more units than the average of every order, its own included. Return the `order_id` of all unbalanced orders.",
  "WITH Summary AS (\n    SELECT order_id, MAX(units) AS largest, AVG(units) AS average\n    FROM OrderLine\n    GROUP BY order_id\n)\nSELECT order_id\nFROM Summary\nWHERE largest > (SELECT MAX(average) FROM Summary);",
  "SELECT order_id FROM OrderLine o GROUP BY order_id HAVING NOT EXISTS (SELECT 1 FROM OrderLine x GROUP BY x.order_id HAVING AVG(x.units) >= (SELECT MAX(units) FROM OrderLine y WHERE y.order_id = o.order_id))",
  [("SELECT order_id FROM OrderLine GROUP BY order_id HAVING MAX(units) > AVG(units)", "misread"), (("largest > (", "largest >= ("), "off_by_one")],
  ["If a number is above every average, above which single one is it surely?", "First make a small table with the largest line and the average of each order.", "Use WITH to name that small table. Then compare each largest line with the highest average in it. One named step can be used twice."],
  [dict(OrderLine=[[1, 1, 4], [1, 2, 10], [2, 1, 6], [2, 3, 7], [3, 2, 20], [3, 3, 2], [3, 4, 5]])], ["The averages are 7, 6.5 and 9. The largest lines are 10, 7 and 20."],
  lambda: [dict(OrderLine=[]), dict(OrderLine=[[1, 1, 5]]), dict(OrderLine=[[1, 1, 5], [2, 1, 5], [2, 2, 4]])] + many(lambda n: dict(OrderLine=uniq([[r(1, 6), r(1, 9), r(1, 20)] for _ in range(n)], 0, 1)), 8, 15, 30, 50))

E("missing-ticket-numbers", "Missing Ticket Numbers", "sql-subqueries", "recursive-query", "medium", "find-the-missing-ids",
  [T("Ticket", "id int, holder", "`id` is unique and positive.")], "id",
  "Tickets should be numbered 1, 2, 3 and so on up to the largest `id` in the table. Return all missing numbers as `id`, from small to large. An empty table gives no rows.",
  "WITH RECURSIVE Number(id) AS (\n    SELECT 1\n    UNION ALL\n    SELECT id + 1 FROM Number WHERE id < (SELECT MAX(id) FROM Ticket)\n)\nSELECT id\nFROM Number\nWHERE id <= (SELECT MAX(id) FROM Ticket) AND id NOT IN (SELECT id FROM Ticket)\nORDER BY id;",
  "SELECT n.value AS id FROM (SELECT MAX(id) AS top FROM Ticket) m, generate_series(1, m.top) n EXCEPT SELECT id FROM Ticket ORDER BY 1".replace("generate_series(1, m.top) n", "json_each('[' || substr(replace(hex(zeroblob(m.top)), '00', ',1'), 2) || ']') n").replace("n.value AS id", "n.key + 1 AS id"),
  [("SELECT id + 1 AS id FROM Ticket WHERE id + 1 NOT IN (SELECT id FROM Ticket) AND id < (SELECT MAX(id) FROM Ticket) ORDER BY id", "misread")],
  ["The missing numbers are in no table. Where can they come from?", "A recursive query can count.", "Start with 1 and keep adding 1 while the number is below the largest id. That gives all numbers. Then keep those that are not in the table."],
  [dict(Ticket=[[2, 'Ida'], [3, 'Max'], [6, 'Eli']])], ["1, 4 and 5 are missing."],
  lambda: [dict(Ticket=[]), dict(Ticket=[[1, "A"]]), dict(Ticket=[[3, "A"]]), dict(Ticket=[[2, "A"], [1, "B"]])] + many(lambda n: dict(Ticket=[[i, name(i)] for i in random.sample(range(1, 2 * n), n)]), 4, 12, 40), compare="rows_in_order")

E("everyone-under-the-captain", "Everyone Under the Captain", "sql-subqueries", "recursive-query", "medium", "all-people-report-to-the-given-manager",
  [T("Sailor", "id int, name, boss_id int", "`id` is unique. The captain has id 1 and is their own boss. Others can also be their own boss, but then they belong to another ship.")], "id",
  "Return the `id` of every sailor who reports to the captain, directly or through other bosses. The captain is not part of the answer.",
  "WITH RECURSIVE Under(id) AS (\n    SELECT id FROM Sailor WHERE boss_id = 1 AND id <> 1\n    UNION ALL\n    SELECT s.id\n    FROM Sailor s\n    JOIN Under u ON s.boss_id = u.id\n)\nSELECT id FROM Under;",
  "WITH RECURSIVE Up(start, now) AS (SELECT id, boss_id FROM Sailor UNION SELECT u.start, s.boss_id FROM Up u JOIN Sailor s ON s.id = u.now) SELECT start FROM Up WHERE now = 1 AND start <> 1",
  [("SELECT id FROM Sailor WHERE boss_id = 1 AND id <> 1", "misread"), ("SELECT a.id FROM Sailor a JOIN Sailor b ON a.boss_id = b.id WHERE b.boss_id = 1 AND a.id <> 1", "misread")],
  ["How many joins do you need if you do not know how deep the chain is?", "Let a query build on its own result.", "Start with those directly below the captain. In the recursive part, add everyone whose boss was already found. Leave out the captain at the start, or the query would never end."],
  [dict(Sailor=[[1, 'Cap', 1], [5, 'Ida', 1], [6, 'Max', 5], [9, 'Eli', 6], [10, 'Zoe', 10], [12, 'Pia', 10]])], ["9 reports to 6, 6 to 5 and 5 to the captain."],
  lambda: [dict(Sailor=[[1, "A", 1]]), dict(Sailor=[[1, "A", 1], [2, "B", 2]])] + [dict(Sailor=[[1, "A", 1], [2, "B", 2]] + [[i, name(i), r(1, i - 1)] for i in range(3, n)]) for n in (5, 8, 20, 40)] + [dict(Sailor=[[1, "A", 1]] + [[i, name(i), i - 1] for i in range(2, 30)])])

E("undone-chores", "Undone Chores", "sql-subqueries", "recursive-query", "hard", "find-the-subtasks-that-did-not-execute",
  [T("Chore", "id int, parts int", "`id` is unique. A chore has parts numbered 1 to `parts`, between 1 and 20."), T("Done", "chore_id int, part int", "Both columns together are unique. Every row is a real part of a real chore.")], "chore_id, part",
  "Return every part that was not done, as `chore_id` and `part`.",
  "WITH RECURSIVE Every(chore_id, part) AS (\n    SELECT id, parts FROM Chore\n    UNION ALL\n    SELECT chore_id, part - 1 FROM Every WHERE part > 1\n)\nSELECT e.chore_id, e.part\nFROM Every e\nLEFT JOIN Done d ON d.chore_id = e.chore_id AND d.part = e.part\nWHERE d.part IS NULL;",
  "WITH d(x) AS (VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10),(11),(12),(13),(14),(15),(16),(17),(18),(19),(20)) SELECT id, x FROM Chore JOIN d ON x <= parts EXCEPT SELECT chore_id, part FROM Done",
  [(("part > 1", "part > 2"), "off_by_one"), (("d.chore_id = e.chore_id AND ", ""), "wrong_join")],
  ["First you need a list of all parts. Which table has it?", "None has it. Build it with a recursive query that counts down.", "Start each chore with its number of parts, then count down to 1. That gives every part. Join the done ones with LEFT JOIN and keep the rows without a partner."],
  [dict(Chore=[[5, 2], [6, 3], [8, 2]], Done=[[5, 1], [5, 2], [6, 3]])], ["Chore 5 is finished, nothing of chore 8 is."],
  lambda: [dict(Chore=[], Done=[]), dict(Chore=[[1, 1]], Done=[]), dict(Chore=[[1, 1]], Done=[[1, 1]])] + many(lambda n: (lambda c: dict(Chore=c, Done=[[i, k] for i, p in c for k in range(1, p + 1) if random.random() < .6]))([[i, r(1, 8)] for i in range(1, n)]), 4, 7, 12))

E("first-year-of-sale", "First Year of Each Toy", "sql-subqueries", "scalar-subquery", "medium", "product-sales-analysis-iii",
  [T("YearSale", "id int, toy_id int, year int, units int, price int", "`id` and `year` together are unique. A toy can have several rows in one year.")], "toy_id, first_year, units, price",
  "For each toy find the first year in which it was sold. Return all sales of that year with `toy_id`, `first_year`, `units` and `price`.",
  "SELECT s.toy_id, s.year AS first_year, s.units, s.price\nFROM YearSale s\nWHERE s.year = (\n    SELECT MIN(year)\n    FROM YearSale\n    WHERE toy_id = s.toy_id\n);",
  "SELECT toy_id, year, units, price FROM (SELECT *, RANK() OVER (PARTITION BY toy_id ORDER BY year) AS n FROM YearSale) WHERE n = 1",
  [("SELECT toy_id, MIN(year), units, price FROM YearSale GROUP BY toy_id", "wrong_group"), (("    WHERE toy_id = s.toy_id\n", ""), "misread")],
  ["Can the first year have more than one row?", "For each row, compare its year with the first year of the same toy.", "A subquery in WHERE can look at the current row outside. It finds the smallest year for this toy. GROUP BY alone would merge rows that you still need."],
  [dict(YearSale=[[1, 30, 2024, 5, 12], [2, 30, 2024, 8, 11], [3, 30, 2025, 9, 12], [4, 41, 2026, 7, 25]])], ["Toy 30 has two sales in its first year."],
  lambda: [dict(YearSale=[]), dict(YearSale=[[1, 1, 2020, 1, 1]])] + many(lambda n: dict(YearSale=[[i, r(1, 5), r(2020, 2026), r(1, 30), r(5, 90)] for i in range(n)]), 7, 15, 30, 60))

# Windows
E("three-month-savings", "Three Month Savings", "sql-windows", "running-totals", "hard", "find-cumulative-salary-of-an-employee",
  [T("Saving", "person_id int, month int, amount int", "`person_id` and `month` together are unique. `month` goes from 1 to 12, all in one year.")], "person_id, month, total",
  "For each person and each month in which this person has a row, add up the savings of that month and of the two calendar months before it. A month without a row counts as 0. Leave out the most recent month of each person. Return `person_id`, `month` and `total`, sorted by `person_id`, then by `month` from high to low.",
  "WITH Rolling AS (\n    SELECT person_id, month,\n           SUM(amount) OVER (\n               PARTITION BY person_id ORDER BY month\n               RANGE BETWEEN 2 PRECEDING AND CURRENT ROW\n           ) AS total,\n           MAX(month) OVER (PARTITION BY person_id) AS latest\n    FROM Saving\n)\nSELECT person_id, month, total\nFROM Rolling\nWHERE month < latest\nORDER BY person_id, month DESC;",
  "SELECT a.person_id, a.month, SUM(b.amount) FROM Saving a JOIN Saving b ON a.person_id = b.person_id AND b.month BETWEEN a.month - 2 AND a.month WHERE a.month <> (SELECT MAX(month) FROM Saving WHERE person_id = a.person_id) GROUP BY a.person_id, a.month ORDER BY 1, 2 DESC",
  [(("RANGE BETWEEN", "ROWS BETWEEN"), "misread"), (("WHERE month < latest\n", ""), "misread")],
  ["If May is missing, which rows count for June?", "A window can look at a range of values, not only at a number of rows.", "Use SUM as a window function per person, ordered by month, with `RANGE BETWEEN 2 PRECEDING AND CURRENT ROW`. ROWS would jump over gaps. A second window finds the latest month, which you filter out in an outer query."],
  [dict(Saving=[[1, 2, 10], [1, 3, 25], [1, 4, 15], [1, 8, 60], [1, 9, 70], [2, 5, 40], [2, 6, 5]])], ["In month 8 there is nothing from months 6 and 7. Month 9 is the latest."],
  lambda: [dict(Saving=[]), dict(Saving=[[1, 5, 10]]), dict(Saving=[[1, 1, 5], [1, 4, 5], [1, 6, 5], [1, 12, 1]])] + many(lambda n: dict(Saving=uniq([[r(1, 5), r(1, 12), r(5, 99)] for _ in range(n)], 0, 1)), 10, 25, 45), compare="rows_in_order")

E("team-score-so-far", "Team Score So Far", "sql-windows", "running-totals", "medium", "running-total-for-different-genders",
  [T("Point", "player, team, day, points int", "`team` and `day` together are unique.")], "team, day, total",
  "Return for each `team` and `day` the points the team has collected up to and including that day, as `total`. Sort by `team`, then by `day`.",
  "SELECT team, day,\n       SUM(points) OVER (PARTITION BY team ORDER BY day) AS total\nFROM Point\nORDER BY team, day;",
  "SELECT a.team, a.day, SUM(b.points) FROM Point a JOIN Point b ON b.team = a.team AND b.day <= a.day GROUP BY a.team, a.day ORDER BY a.team, a.day",
  [(("PARTITION BY team ORDER BY day", "ORDER BY day"), "wrong_group"), ((" ORDER BY day) AS", ") AS"), "misread")],
  ["Which earlier rows belong to the total of a given row?", "A window function adds up without merging the rows.", "`SUM(points) OVER (PARTITION BY team ORDER BY day)` starts again for each team and grows day by day."],
  [dict(Point=[['Ida', 'green', '2026-04-03', 8], ['Max', 'green', '2026-04-10', 5], ['Eli', 'amber', '2026-04-05', 12], ['Zoe', 'amber', '2026-04-06', 1]])], [""],
  lambda: [dict(Point=[]), dict(Point=[["A", "x", day(3), 5]])] + many(lambda n: dict(Point=uniq([[name(i), pick("red", "blue", "green"), day(r(0, 40)), r(-3, 20)] for i in range(n)], 1, 2)), 8, 20, 40, 60), compare="rows_in_order")

E("three-latest-letters", "Three Latest Letters", "sql-windows", "top-per-group", "medium", "the-most-recent-three-orders",
  [T("Friend", "id int, name", "`id` is unique."), T("Letter", "id int, day, friend_id int", "`id` is unique. A friend gets at most one letter a day.")], "name, friend_id, letter_id, day",
  "Return for each friend the three latest letters, or fewer if there are not three. The columns are `name`, `friend_id`, `letter_id` and `day`. Sort by `name`, then by `friend_id`, then by `day` from new to old. Leave out friends without letters.",
  "WITH Numbered AS (\n    SELECT id, day, friend_id,\n           ROW_NUMBER() OVER (PARTITION BY friend_id ORDER BY day DESC) AS place\n    FROM Letter\n)\nSELECT f.name, f.id AS friend_id, n.id AS letter_id, n.day\nFROM Numbered n\nJOIN Friend f ON f.id = n.friend_id\nWHERE n.place <= 3\nORDER BY f.name, f.id, n.day DESC;",
  "SELECT f.name, f.id, l.id, l.day FROM Letter l JOIN Friend f ON f.id = l.friend_id WHERE (SELECT COUNT(*) FROM Letter x WHERE x.friend_id = l.friend_id AND x.day > l.day) < 3 ORDER BY 1, 2, 4 DESC",
  [(("place <= 3", "place < 3"), "off_by_one"), (("PARTITION BY friend_id ORDER BY day DESC", "PARTITION BY friend_id ORDER BY day"), "wrong_order")],
  ["How would you number the letters of one friend?", "Give each letter a place within its friend, newest first.", "ROW_NUMBER with PARTITION BY friend and ORDER BY day DESC gives 1, 2, 3 and so on. WHERE cannot see a window function, so number in a first step and filter in the next."],
  [dict(Friend=[[1, 'Uma'], [2, 'Leo'], [3, 'Kim']], Letter=[[1, '2026-04-02', 1], [2, '2026-04-05', 1], [3, '2026-03-20', 1], [4, '2026-04-09', 1], [5, '2026-04-01', 2]])], ["Uma has four letters, so the oldest is left out. Kim has none."],
  lambda: [dict(Friend=[], Letter=[]), dict(Friend=[[2, "A"], [1, "A"]], Letter=[[5, day(1), 1], [6, day(1), 2]])] + many(lambda n: dict(Friend=[[i, name(i % 4)] for i in range(n)], Letter=[[k, *x] for k, x in enumerate(uniq([[day(r(0, 60)), r(0, n - 1)] for _ in range(5 * n)]))]), 2, 4, 7, 12), compare="rows_in_order")

E("middle-pay", "Middle Pay", "sql-windows", "row-ranking", "hard", "median-employee-salary",
  [T("Worker", "id int, firm, pay int", "`id` is unique.")], "id, firm, pay",
  "Sort the workers of each firm by `pay`, and equal pay by `id`. Return `id`, `firm` and `pay` of the worker in the middle. If a firm has an even number of workers, return both in the middle.",
  "WITH Placed AS (\n    SELECT id, firm, pay,\n           ROW_NUMBER() OVER (PARTITION BY firm ORDER BY pay, id) AS place,\n           COUNT(*) OVER (PARTITION BY firm) AS size\n    FROM Worker\n)\nSELECT id, firm, pay\nFROM Placed\nWHERE place IN ((size + 1) / 2, size / 2 + 1);",
  "WITH a AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY firm ORDER BY pay, id) AS up, ROW_NUMBER() OVER (PARTITION BY firm ORDER BY pay DESC, id DESC) AS down FROM Worker) SELECT id, firm, pay FROM a WHERE abs(up - down) <= 1",
  [(("IN ((size + 1) / 2, size / 2 + 1)", "= (size + 1) / 2"), "misread"), (("ORDER BY pay, id)", "ORDER BY id)"), "misread")],
  ["Which places are in the middle of 5 rows? And of 6?", "Number the rows of each firm and also count them.", "For 5 rows it is place 3, for 6 rows places 3 and 4. With whole-number division, `(size + 1) / 2` and `size / 2 + 1` give both cases. Number with ROW_NUMBER and count with a window."],
  [dict(Worker=[[1, 'A', 50], [2, 'A', 20], [3, 'A', 35], [4, 'A', 90], [5, 'B', 30], [6, 'B', 30], [7, 'B', 10]])], ["A has four workers, so two are in the middle. In B, 5 comes before 6."],
  lambda: [dict(Worker=[]), dict(Worker=[[1, "A", 5]]), dict(Worker=[[2, "A", 5], [1, "A", 5]]), dict(Worker=[[3, "A", 5], [2, "A", 5], [1, "A", 5]])] + many(lambda n: dict(Worker=[[i, pick("A", "B", "C"), r(1, 12)] for i in random.sample(range(99), n)]), 8, 20, 45))

# Interview cases
E("runs-of-page-numbers", "Runs of Page Numbers", "sql-analytics", "gaps-and-islands", "medium", "find-the-start-and-end-number-of-continuous-ranges",
  [T("Page", "number int", "`number` is unique.")], "first_page, last_page",
  "An old book has lost some pages. Return each unbroken run of page numbers with its `first_page` and `last_page`, sorted by `first_page`. A single page is a run too.",
  "WITH Marked AS (\n    SELECT number, number - ROW_NUMBER() OVER (ORDER BY number) AS run\n    FROM Page\n)\nSELECT MIN(number) AS first_page, MAX(number) AS last_page\nFROM Marked\nGROUP BY run\nORDER BY first_page;",
  "SELECT a.number, (SELECT MIN(b.number) FROM Page b WHERE b.number >= a.number AND b.number + 1 NOT IN (SELECT number FROM Page)) FROM Page a WHERE a.number - 1 NOT IN (SELECT number FROM Page) ORDER BY 1",
  [("SELECT MIN(number), MAX(number) FROM Page HAVING COUNT(*) > 0", "wrong_group")],
  ["Write the pages 1, 2, 3, 7, 8 and below them 1, 2, 3, 4, 5. What do you notice about the differences?", "Page number minus row number is the same within a run.", "Number the pages in order. In an unbroken run both numbers grow by one, so their difference stays the same and jumps after a gap. Group by this difference and take the smallest and largest page. This trick is called gaps and islands."],
  [dict(Page=[[4], [5], [9], [11], [12], [13]])], ["The runs are 4 to 5, 9 and 11 to 13."],
  lambda: [dict(Page=[]), dict(Page=[[5]]), dict(Page=[[2], [1]])] + many(lambda n: dict(Page=[[i] for i in random.sample(range(1, 2 * n), n)]), 5, 15, 30, 60), compare="rows_in_order")

E("five-day-streaks", "Five Day Streaks", "sql-analytics", "gaps-and-islands", "medium", "active-users",
  [T("Account", "id int, name", "`id` is unique."), T("Session", "account_id int, day", "Rows can repeat, because someone can log in several times a day.")], "id, name",
  "Return `id` and `name` of everyone who logged in on at least five days in a row. Sort by `id`.",
  "WITH Days AS (\n    SELECT DISTINCT account_id, day FROM Session\n),\nMarked AS (\n    SELECT account_id,\n           JULIANDAY(day) - ROW_NUMBER() OVER (PARTITION BY account_id ORDER BY day) AS streak\n    FROM Days\n)\nSELECT a.id, a.name\nFROM Account a\nWHERE a.id IN (\n    SELECT account_id FROM Marked GROUP BY account_id, streak HAVING COUNT(*) >= 5\n)\nORDER BY a.id;",
  "SELECT DISTINCT a.id, a.name FROM Account a JOIN Session s ON s.account_id = a.id WHERE (SELECT COUNT(DISTINCT t.day) FROM Session t WHERE t.account_id = a.id AND t.day BETWEEN s.day AND date(s.day, '+4 days')) = 5 ORDER BY a.id",
  [(("SELECT DISTINCT account_id, day", "SELECT account_id, day"), "wrong_duplicates"), ("SELECT a.id, a.name FROM Account a JOIN Session s ON s.account_id = a.id GROUP BY a.id, a.name HAVING COUNT(DISTINCT s.day) >= 5 ORDER BY a.id", "misread")],
  ["Is five different days enough?", "Find runs of days, as in gaps and islands.", "Remove repeated days first. Number the days of each account. The day minus this number stays the same within a streak. Group by account and that value, and keep groups with at least five rows."],
  [dict(Account=[[2, 'Nora'], [5, 'Emil']], Session=[[5, '2026-03-29'], [2, '2026-03-29'], [5, '2026-03-30'], [5, '2026-03-31'], [5, '2026-03-31'], [2, '2026-03-31'], [5, '2026-04-01'], [5, '2026-04-02']])], ["Emil logged in every day from 29 March to 2 April."],
  lambda: [dict(Account=[], Session=[]), dict(Account=[[1, "A"]], Session=[[1, day(k)] for k in (0, 1, 2, 3)]), dict(Account=[[1, "A"]], Session=[[1, day(k)] for k in (0, 1, 2, 2, 3, 5)]), dict(Account=[[1, "A"], [2, "B"]], Session=[[1, day(k)] for k in (0, 1, 2, 4, 5, 6)] + [[2, day(k)] for k in range(9)])] + many(lambda n: dict(Account=[[i, name(i)] for i in range(n)], Session=[[r(0, n - 1), day(r(0, 11))] for _ in range(11 * n)]), 2, 4, 6), compare="rows_in_order")

E("free-seats-together", "Free Seats Together", "sql-analytics", "gaps-and-islands", "easy", "consecutive-available-seats",
  [T("Seat", "id int, free int", "`id` is unique and counts along one row without gaps. `free` is 1 or 0.")], "id",
  "Return the `id` of all free seats that have a free seat directly next to them. Sort from small to large.",
  "SELECT DISTINCT a.id\nFROM Seat a\nJOIN Seat b ON ABS(a.id - b.id) = 1\nWHERE a.free = 1 AND b.free = 1\nORDER BY a.id;",
  "SELECT id FROM (SELECT id, free, LAG(free, 1, 0) OVER (ORDER BY id) AS before, LEAD(free, 1, 0) OVER (ORDER BY id) AS after FROM Seat) WHERE free = 1 AND (before = 1 OR after = 1) ORDER BY id",
  [(("DISTINCT ", ""), "wrong_duplicates"), (("ABS(a.id - b.id) = 1", "a.id = b.id - 1"), "wrong_join")],
  ["How can a query see the neighbour of a seat?", "Join the table with itself, or look at the row before and after.", "Pair each seat with those whose id differs by 1, and keep pairs where both are free. A seat between two free ones appears twice, so use DISTINCT. LAG and LEAD do the same without a join."],
  [dict(Seat=[[1, 1], [2, 1], [3, 0], [4, 1], [5, 0], [6, 1], [7, 1]])], ["Seat 4 has no free neighbour."],
  lambda: [dict(Seat=[]), dict(Seat=[[1, 1]]), dict(Seat=[[1, 1], [2, 1]])] + many(lambda n: dict(Seat=[[i, pick(0, 1, 1)] for i in range(1, n)]), 6, 15, 30, 60), compare="rows_in_order")

E("good-and-bad-days", "Good and Bad Days", "sql-analytics", "gaps-and-islands", "hard", "report-contiguous-dates",
  [T("Failed", "day", "`day` is unique."), T("Passed", "day", "`day` is unique. No day is in both tables.")], "state, first_day, last_day",
  "A machine runs at most once a day, and each run either passed or failed. Join neighbouring days with the same result into one period, for the year 2026 only. Return `state` (`passed` or `failed`), `first_day` and `last_day`, sorted by `first_day`. A day without a run also ends a period.",
  "WITH Run AS (\n    SELECT 'failed' AS state, day FROM Failed\n    UNION ALL\n    SELECT 'passed', day FROM Passed\n),\nMarked AS (\n    SELECT state, day,\n           JULIANDAY(day) - ROW_NUMBER() OVER (PARTITION BY state ORDER BY day) AS period\n    FROM Run\n    WHERE day BETWEEN '2026-01-01' AND '2026-12-31'\n)\nSELECT state, MIN(day) AS first_day, MAX(day) AS last_day\nFROM Marked\nGROUP BY state, period\nORDER BY first_day;",
  "WITH r AS (SELECT 'failed' AS s, day FROM Failed UNION SELECT 'passed', day FROM Passed), y AS (SELECT * FROM r WHERE day LIKE '2026-%'), m AS (SELECT *, SUM(new) OVER (ORDER BY day) AS g FROM (SELECT *, CASE WHEN LAG(s) OVER (ORDER BY day) = s AND LAG(day) OVER (ORDER BY day) = date(day, '-1 day') THEN 0 ELSE 1 END AS new FROM y)) SELECT s, MIN(day), MAX(day) FROM m GROUP BY g ORDER BY 2",
  [(("GROUP BY state, period", "GROUP BY state"), "wrong_group"), (("    WHERE day BETWEEN '2026-01-01' AND '2026-12-31'\n", ""), "misread")],
  ["How do you recognise that two days belong to the same period?", "Stack both tables with a label, then treat each label as gaps and islands.", "UNION ALL with a fixed text gives one list. Number the days separately for each state. The date minus this number is the same within a period. Group by state and that value."],
  [dict(Failed=[['2025-12-31'], ['2026-01-03']], Passed=[['2026-01-01'], ['2026-01-02'], ['2026-01-04'], ['2026-01-06']])], ["The day in 2025 is ignored. There was no run on January 5, so that ends a period."],
  lambda: [dict(Failed=[], Passed=[]), dict(Failed=[["2026-02-01"], ["2026-02-03"]], Passed=[])] + many(lambda n: (lambda days: dict(Failed=[[d] for d in days if ord(d[-1]) % 3 == 0], Passed=[[d] for d in days if ord(d[-1]) % 3]))([day(k, "2025-12-20") for k in sorted(random.sample(range(2 * n), n))]), 12, 25, 45), compare="rows_in_order")
