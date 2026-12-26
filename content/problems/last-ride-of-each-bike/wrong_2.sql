SELECT bike, MAX(ended) AS last_used
FROM Ride
GROUP BY bike
ORDER BY last_used, bike;
