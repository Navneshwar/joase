SELECT day, stall,
       COUNT(DISTINCT seller_id) AS sellers,
       COUNT(DISTINCT taster_id) AS tasters
FROM Sample
GROUP BY day, stall;
