WITH Marked AS (
  SELECT stand_id, thing, pieces,
         ROW_NUMBER() OVER (PARTITION BY stand_id ORDER BY price DESC) AS from_top,
         ROW_NUMBER() OVER (PARTITION BY stand_id ORDER BY price) AS from_bottom,
         COUNT(*) OVER (PARTITION BY stand_id) AS things
  FROM Stock
)
SELECT s.stand_id, s.name, s.place, d.thing AS dearest, c.thing AS cheapest,
       ROUND(1.0 * c.pieces / d.pieces, 2) AS ratio
FROM Stands s
JOIN Marked d ON d.stand_id = s.stand_id AND d.from_top = 1
JOIN Marked c ON c.stand_id = s.stand_id AND c.from_bottom = 1
WHERE d.things >= 3 AND d.pieces < c.pieces
ORDER BY ratio DESC, s.name;
