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
