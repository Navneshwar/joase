SELECT p.fruit_id,
       COALESCE(ROUND(AVG(p.price), 2), 0) AS average
FROM Price p
LEFT JOIN Sold s
  ON s.fruit_id = p.fruit_id AND s.day BETWEEN p.from_day AND p.to_day
GROUP BY p.fruit_id;
