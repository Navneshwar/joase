WITH Rolling AS (
    SELECT person_id, month,
           SUM(amount) OVER (
               PARTITION BY person_id ORDER BY month
               RANGE BETWEEN 2 PRECEDING AND CURRENT ROW
           ) AS total,
           MAX(month) OVER (PARTITION BY person_id) AS latest
    FROM Saving
)
SELECT person_id, month, total
FROM Rolling
WHERE month < latest
ORDER BY person_id, month DESC;
