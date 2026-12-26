SELECT team, day,
       SUM(points) OVER (PARTITION BY team) AS total
FROM Point
ORDER BY team, day;
