SELECT day, swimmer_id, MAX(minute_out) - MIN(minute_in) AS minutes
FROM Swim
GROUP BY day, swimmer_id;
