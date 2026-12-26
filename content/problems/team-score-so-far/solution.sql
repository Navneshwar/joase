SELECT team, day,
       SUM(points) OVER (PARTITION BY team ORDER BY day) AS total
FROM Point
ORDER BY team, day;
