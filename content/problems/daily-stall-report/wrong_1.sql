SELECT day, stall,
       COUNT(DISTINCT seller_id) AS sellers,
       COUNT(taster_id) AS tasters
FROM Sample
GROUP BY day, stall;
