SELECT id, name FROM Toy WHERE id NOT IN (SELECT toy_id FROM ToySale WHERE day < '2026-01-01' OR day > '2026-03-31')
