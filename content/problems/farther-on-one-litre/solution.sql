WITH Halves AS (
  SELECT rider_id,
         AVG(CASE WHEN SUBSTR(ridden_on, 6, 2) <= '06' THEN km / litres END) AS first_half,
         AVG(CASE WHEN SUBSTR(ridden_on, 6, 2) > '06' THEN km / litres END) AS second_half
  FROM Rides
  GROUP BY rider_id
)
SELECT r.rider_id, r.name, ROUND(first_half, 2) AS first_half, ROUND(second_half, 2) AS second_half,
       ROUND(second_half - first_half, 2) AS better_by
FROM Halves h
JOIN Riders r ON r.rider_id = h.rider_id
WHERE second_half > first_half
ORDER BY better_by DESC, r.name;
