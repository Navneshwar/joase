WITH scored AS (
    SELECT first AS player, first_points AS points FROM Match
    UNION ALL
    SELECT second, second_points FROM Match
), ranked AS (
    SELECT p.team, p.id AS player,
           ROW_NUMBER() OVER (PARTITION BY p.team ORDER BY COALESCE(SUM(s.points), 0) DESC, p.id DESC) AS place
    FROM Player AS p
    LEFT JOIN scored AS s ON s.player = p.id
    GROUP BY p.team, p.id
)
SELECT team, player
FROM ranked
WHERE place = 1
