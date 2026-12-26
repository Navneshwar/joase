WITH RECURSIVE Number(id) AS (
    SELECT 1
    UNION ALL
    SELECT id + 1 FROM Number WHERE id < (SELECT MAX(id) FROM Ticket)
)
SELECT id
FROM Number
WHERE id <= (SELECT MAX(id) FROM Ticket) AND id NOT IN (SELECT id FROM Ticket)
ORDER BY id;
