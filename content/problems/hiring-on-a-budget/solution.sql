WITH costs AS (
    SELECT level, SUM(pay) OVER (PARTITION BY level ORDER BY pay) AS upto
    FROM Applicant
), seniors AS (
    SELECT COUNT(*) AS hired, COALESCE(MAX(upto), 0) AS spent
    FROM costs
    WHERE level = 'senior' AND upto <= 70000
)
SELECT 'senior' AS level, hired FROM seniors
UNION ALL
SELECT 'junior', COUNT(*)
FROM costs
WHERE level = 'junior' AND upto <= 70000 - (SELECT spent FROM seniors)
