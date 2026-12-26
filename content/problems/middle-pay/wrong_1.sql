WITH Placed AS (
    SELECT id, firm, pay,
           ROW_NUMBER() OVER (PARTITION BY firm ORDER BY pay, id) AS place,
           COUNT(*) OVER (PARTITION BY firm) AS size
    FROM Worker
)
SELECT id, firm, pay
FROM Placed
WHERE place = (size + 1) / 2;
