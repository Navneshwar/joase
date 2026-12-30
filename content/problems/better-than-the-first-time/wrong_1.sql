WITH Marked AS (
  SELECT runner_id, distance, points,
         ROW_NUMBER() OVER (PARTITION BY runner_id, distance ORDER BY run_on) AS from_start,
         ROW_NUMBER() OVER (PARTITION BY runner_id, distance ORDER BY run_on DESC) AS from_end
  FROM Runs
)
SELECT a.runner_id, a.distance, a.points AS first_points, b.points AS latest_points
FROM Marked a
JOIN Marked b ON b.runner_id = a.runner_id AND b.distance = a.distance
WHERE a.from_start = 1 AND b.from_end = 1 AND b.points >= a.points
ORDER BY a.runner_id, a.distance;
