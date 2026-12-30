WITH Halves AS (
  SELECT rider_id,
         SUM(CASE WHEN SUBSTR(ridden_on, 6, 2) <= '06' THEN km END) / SUM(CASE WHEN SUBSTR(ridden_on, 6, 2) <= '06' THEN litres END) AS first_half,
         SUM(CASE WHEN SUBSTR(ridden_on, 6, 2) > '06' THEN km END) / SUM(CASE WHEN SUBSTR(ridden_on, 6, 2) > '06' THEN litres END) AS second_half
  FROM Rides
  GROUP BY rider_id
)
SELECT r.rider_id, r.name, ROUND(first_half, 2), ROUND(second_half, 2), ROUND(second_half - first_half, 2) AS better_by
FROM Halves h
JOIN Riders r ON r.rider_id = h.rider_id
WHERE second_half > first_half
ORDER BY better_by DESC, r.name;
