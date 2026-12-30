WITH Marked AS (
  SELECT baker_id, stars,
         ROW_NUMBER() OVER (PARTITION BY baker_id ORDER BY tasted_on DESC) AS place,
         LAG(stars) OVER (PARTITION BY baker_id ORDER BY tasted_on) AS before1,
         LAG(stars, 2) OVER (PARTITION BY baker_id ORDER BY tasted_on) AS before2
  FROM Tastings
)
SELECT b.baker_id, b.name, m.stars - m.before2 AS gain
FROM Marked m
JOIN Bakers b ON b.baker_id = m.baker_id
WHERE m.place = 1 AND m.before2 <= m.before1 AND m.before1 < m.stars
ORDER BY gain DESC, b.name;
