WITH RECURSIVE Parts AS (
  SELECT visit_id, address, '' AS part, address || '.' AS rest, 0 AS place
  FROM Visits
  UNION ALL
  -- Cut off one number at a time.
  SELECT visit_id, address, SUBSTR(rest, 1, INSTR(rest, '.') - 1), SUBSTR(rest, INSTR(rest, '.') + 1), place + 1
  FROM Parts
  WHERE rest <> ''
),
Checked AS (
  SELECT visit_id, address, MAX(place) AS numbers,
         MAX(CAST(part AS INTEGER) >= 255 OR (LENGTH(part) > 1 AND part LIKE '0%')) AS bad
  FROM Parts
  GROUP BY visit_id, address
)
SELECT address, COUNT(*) AS broken_count
FROM Checked
WHERE numbers <> 4 OR bad
GROUP BY address
ORDER BY broken_count DESC, address DESC;
