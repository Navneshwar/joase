WITH daily AS (SELECT member, day, sum(units) AS units FROM Entry GROUP BY member,day)
SELECT member, day, sum(units) OVER (PARTITION BY member ORDER BY day) AS balance FROM daily;
