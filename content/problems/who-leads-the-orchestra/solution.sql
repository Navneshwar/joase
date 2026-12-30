WITH RECURSIVE Below AS (
  -- Every player is the start of their own team.
  SELECT player_id AS boss, player_id AS member, pay, 0 AS steps
  FROM Players
  UNION ALL
  SELECT b.boss, p.player_id, p.pay, b.steps + 1
  FROM Below b
  JOIN Players p ON p.leader_id = b.member
),
Levels AS (
  -- A player at level 3 is in three teams: their own and two above.
  SELECT member, COUNT(*) AS level
  FROM Below
  GROUP BY member
)
SELECT p.player_id, p.name, l.level, COUNT(*) - 1 AS team_size, SUM(b.pay) AS budget
FROM Players p
JOIN Levels l ON l.member = p.player_id
JOIN Below b ON b.boss = p.player_id
GROUP BY p.player_id, p.name, l.level
ORDER BY l.level, budget DESC, p.name;
