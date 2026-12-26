SELECT day, swimmer_id, SUM(minute_out - minute_in) AS minutes
FROM Swim
GROUP BY day, swimmer_id;
