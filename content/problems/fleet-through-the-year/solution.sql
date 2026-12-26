WITH RECURSIVE months(month, name) AS (
    SELECT 1, '2026-01'
    UNION ALL
    SELECT month + 1, '2026-' || SUBSTR('0' || (month + 1), -2) FROM months WHERE month < 12
)
SELECT m.month,
       (SELECT COUNT(*) FROM Driver WHERE SUBSTR(joined, 1, 7) <= m.name) AS drivers,
       (SELECT COUNT(*) FROM Trip AS t JOIN Taken AS k ON k.trip = t.id WHERE SUBSTR(t.day, 1, 7) = m.name) AS trips
FROM months AS m
