WITH spans AS (SELECT *,lead(day) OVER (PARTITION BY ware ORDER BY day) AS until_day FROM Price)
SELECT w.ware,coalesce(s.coins,10) AS coins FROM (SELECT DISTINCT ware FROM Price) w LEFT JOIN spans s
 ON s.ware=w.ware AND s.day<='2026-03-05' AND (s.until_day>'2026-03-05' OR s.until_day IS NULL);
