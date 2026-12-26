SELECT t.id, t.name
FROM Toy t
JOIN ToySale s ON s.toy_id = t.id
GROUP BY t.id, t.name
HAVING MIN(s.day) >= '2026-01-01' AND MAX(s.day) <= '2026-03-31';
