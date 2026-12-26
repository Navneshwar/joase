WITH daily AS (SELECT day, sum(coins) AS coins FROM Tally GROUP BY day),
 totals AS (SELECT day, min(day) OVER () AS first_day, sum(coins) OVER
 (ORDER BY julianday(day) RANGE BETWEEN 6 PRECEDING AND CURRENT ROW) AS total FROM daily)
SELECT day, total, round(total/7.0,2) AS daily_mean FROM totals WHERE day>=date(first_day,'+6 days');
