SELECT day,count(DISTINCT member) AS members FROM Entry
WHERE day BETWEEN '2026-03-01' AND '2026-03-30' GROUP BY day;
