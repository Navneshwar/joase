WITH Weeks AS (
  -- All days from Monday to Sunday share the same Sunday.
  SELECT teacher_id, DATE(given_on, 'weekday 0') AS sunday
  FROM Lessons
  GROUP BY teacher_id, DATE(given_on, 'weekday 0')
  HAVING SUM(hours) >= 20
)
SELECT t.teacher_id, t.name, t.subject, COUNT(*) AS full_weeks
FROM Weeks w
JOIN Teachers t ON t.teacher_id = w.teacher_id
GROUP BY t.teacher_id, t.name, t.subject
HAVING COUNT(*) >= 2
ORDER BY full_weeks DESC, t.name;
