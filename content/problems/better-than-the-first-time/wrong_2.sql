SELECT runner_id, distance, MIN(points) AS first_points, MAX(points) AS latest_points
FROM Runs
GROUP BY runner_id, distance
HAVING MAX(points) > MIN(points)
ORDER BY runner_id, distance;
