WITH RECURSIVE Under(id) AS (
    SELECT id FROM Sailor WHERE boss_id = 1 AND id <> 1
    UNION ALL
    SELECT s.id
    FROM Sailor s
    JOIN Under u ON s.boss_id = u.id
)
SELECT id FROM Under;
