WITH j AS (SELECT judge FROM Vote GROUP BY judge ORDER BY count(*) DESC,judge LIMIT 1),
 p AS (SELECT poster FROM Vote WHERE day>='2026-03-01' AND day<'2026-04-01' GROUP BY poster ORDER BY avg(stars) DESC,poster DESC LIMIT 1)
SELECT 'judge' AS award,judge AS winner FROM j UNION ALL SELECT 'poster',poster FROM p;
