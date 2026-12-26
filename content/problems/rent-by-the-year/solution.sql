WITH years AS (
    SELECT '2024' AS year UNION ALL SELECT '2025' UNION ALL SELECT '2026'
), parts AS (
    -- The part of the rental that lies inside of the year
    SELECT r.boat, y.year, r.per_day,
           MAX(r.start, y.year || '-01-01') AS begins,
           MIN(r.stop, y.year || '-12-31') AS finishes
    FROM Rental AS r
    CROSS JOIN years AS y
)
SELECT p.boat, b.name, p.year,
       CAST(JULIANDAY(p.finishes) - JULIANDAY(p.begins) + 1 AS INT) * p.per_day AS total
FROM parts AS p
JOIN Boat AS b ON b.id = p.boat
WHERE p.begins <= p.finishes
