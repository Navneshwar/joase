WITH Days AS (
    SELECT account_id, day FROM Session
),
Marked AS (
    SELECT account_id,
           JULIANDAY(day) - ROW_NUMBER() OVER (PARTITION BY account_id ORDER BY day) AS streak
    FROM Days
)
SELECT a.id, a.name
FROM Account a
WHERE a.id IN (
    SELECT account_id FROM Marked GROUP BY account_id, streak HAVING COUNT(*) >= 5
)
ORDER BY a.id;
