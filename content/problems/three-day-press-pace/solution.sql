WITH daily AS (SELECT member, day, sum(units) AS total FROM Entry GROUP BY member,day)
SELECT member, day, round(avg(total) OVER (PARTITION BY member ORDER BY julianday(day)
 RANGE BETWEEN 2 PRECEDING AND CURRENT ROW),2) AS mean_units FROM daily;
