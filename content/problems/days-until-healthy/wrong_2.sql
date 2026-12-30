WITH Sick AS (
  SELECT guest_id, MAX(tested_on) AS since
  FROM Tests
  WHERE result = 'Positive'
  GROUP BY guest_id
),
Healthy AS (
  SELECT s.guest_id, s.since, MIN(t.tested_on) AS until
  FROM Sick s
  JOIN Tests t ON t.guest_id = s.guest_id AND t.result = 'Negative' AND t.tested_on > s.since
  GROUP BY s.guest_id, s.since
)
SELECT g.guest_id, g.name, g.age, CAST(JULIANDAY(h.until) - JULIANDAY(h.since) AS INTEGER) AS days
FROM Healthy h
JOIN Guests g ON g.guest_id = h.guest_id
ORDER BY days, g.name;
