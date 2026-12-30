SELECT a.item_id AS item1_id, b.item_id AS item2_id, x.shelf AS shelf1, y.shelf AS shelf2, COUNT(*) AS customers
FROM Baskets a
JOIN Baskets b ON b.customer_id = a.customer_id AND a.item_id <> b.item_id
JOIN Goods x ON x.item_id = a.item_id
JOIN Goods y ON y.item_id = b.item_id
GROUP BY a.item_id, b.item_id, x.shelf, y.shelf
HAVING COUNT(*) >= 3
ORDER BY customers DESC, item1_id, item2_id;
