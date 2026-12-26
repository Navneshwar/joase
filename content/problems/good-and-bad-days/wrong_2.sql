WITH Run AS (
    SELECT 'failed' AS state, day FROM Failed
    UNION ALL
    SELECT 'passed', day FROM Passed
),
Marked AS (
    SELECT state, day,
           JULIANDAY(day) - ROW_NUMBER() OVER (PARTITION BY state ORDER BY day) AS period
    FROM Run
)
SELECT state, MIN(day) AS first_day, MAX(day) AS last_day
FROM Marked
GROUP BY state, period
ORDER BY first_day;
