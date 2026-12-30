WITH Visited AS (
  -- Each customer and shelf once, however many items they bought there.
  SELECT DISTINCT b.customer_id, g.shelf
  FROM Baskets b
  JOIN Goods g ON g.item_id = b.item_id
)
SELECT a.shelf AS shelf1, c.shelf AS shelf2, COUNT(*) AS customers
FROM Visited a
JOIN Visited c ON c.customer_id = a.customer_id AND a.shelf < c.shelf
GROUP BY a.shelf, c.shelf
HAVING COUNT(*) >= 3
ORDER BY customers DESC, shelf1, shelf2;
