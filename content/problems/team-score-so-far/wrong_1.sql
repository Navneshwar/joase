SELECT team, day,
       SUM(points) OVER (ORDER BY day) AS total
FROM Point
ORDER BY team, day;
