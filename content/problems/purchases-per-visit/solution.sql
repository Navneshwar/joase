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
