SELECT r.id, r.joined, COUNT(o.id) AS orders
FROM Reader r
LEFT JOIN BookOrder o
  ON o.reader_id = r.id
WHERE o.day BETWEEN '2026-01-01' AND '2026-12-31'
GROUP BY r.id, r.joined;
