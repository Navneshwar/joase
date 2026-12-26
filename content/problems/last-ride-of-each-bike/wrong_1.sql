SELECT bike, MAX(started) AS last_used
FROM Ride
GROUP BY bike
ORDER BY last_used DESC, bike;
