WITH RECURSIVE Every(chore_id, part) AS (
    SELECT id, parts FROM Chore
    UNION ALL
    SELECT chore_id, part - 1 FROM Every WHERE part > 1
)
SELECT e.chore_id, e.part
FROM Every e
LEFT JOIN Done d ON d.part = e.part
WHERE d.part IS NULL;
