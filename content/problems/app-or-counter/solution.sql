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
