SELECT DISTINCT t.id, t.name FROM Toy t JOIN ToySale s ON s.toy_id = t.id WHERE s.day BETWEEN '2026-01-01' AND '2026-03-31'
