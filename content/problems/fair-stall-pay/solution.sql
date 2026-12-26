WITH averages AS (
    SELECT SUBSTR(p.day, 1, 7) AS month, w.stall,
           AVG(p.amount) OVER (PARTITION BY SUBSTR(p.day, 1, 7), w.stall) AS own,
           AVG(p.amount) OVER (PARTITION BY SUBSTR(p.day, 1, 7)) AS market
    FROM Pay AS p
    JOIN Worker AS w ON w.id = p.worker
)
SELECT DISTINCT month, stall,
       CASE WHEN own > market THEN 'higher' WHEN own < market THEN 'lower' ELSE 'same' END AS comparison
FROM averages
