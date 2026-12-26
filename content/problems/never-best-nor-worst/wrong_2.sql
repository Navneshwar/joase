WITH ranked AS (
    SELECT student,
           ROW_NUMBER() OVER (PARTITION BY exam ORDER BY score) AS from_low,
           RANK() OVER (PARTITION BY exam ORDER BY score DESC) AS from_high
    FROM Result
)
SELECT s.id, s.name
FROM Student AS s
JOIN ranked AS r ON r.student = s.id
GROUP BY s.id, s.name
HAVING MIN(r.from_low) > 1 AND MIN(r.from_high) > 1
