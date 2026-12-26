WITH totals AS (
    SELECT customer, CAST(SUBSTR(day, 1, 4) AS INT) AS year, SUM(price) AS total
    FROM Bill
    GROUP BY customer, year
), steps AS (
    SELECT customer, year, total,
           LAG(year) OVER (PARTITION BY customer ORDER BY year) AS year_before,
           LAG(total) OVER (PARTITION BY customer ORDER BY year) AS total_before
    FROM totals
)
SELECT customer
FROM steps
GROUP BY customer
HAVING SUM(year_before IS NOT NULL AND (year - year_before > 1 OR total <= total_before)) = 0
