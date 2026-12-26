WITH pairs AS (
    SELECT one AS member, two AS friend FROM Friend
    UNION ALL
    SELECT two, one FROM Friend
)
SELECT member, ROUND(100.0 * COUNT(*) / (SELECT COUNT(DISTINCT member) FROM pairs), 2) AS percentage
FROM pairs
GROUP BY member
