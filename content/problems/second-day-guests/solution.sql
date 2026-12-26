WITH starts AS (
    SELECT member, MIN(day) AS start_day
    FROM Visit
    GROUP BY member
)
SELECT s.start_day, COUNT(*) AS members, ROUND(1.0 * COUNT(v.member) / COUNT(*), 2) AS share
FROM starts AS s
LEFT JOIN Visit AS v ON v.member = s.member AND v.day = DATE(s.start_day, '+1 day')
GROUP BY s.start_day
