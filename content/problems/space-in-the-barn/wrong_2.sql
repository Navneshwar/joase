SELECT s.barn, SUM(s.units * c.width * c.length * c.height) AS volume
FROM Stock s
JOIN Crate c ON c.id = s.crate_id
GROUP BY s.barn, s.crate_id;
