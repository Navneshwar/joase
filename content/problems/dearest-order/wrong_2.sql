WITH costs AS (
    SELECT l.orders, l.goods, l.quantity, l.quantity * g.price AS cost
    FROM Line AS l
    JOIN Goods AS g ON g.id = l.goods
), dearest AS (
    SELECT orders
    FROM costs
    GROUP BY orders
    ORDER BY SUM(cost) DESC, orders DESC
    LIMIT 1
)
SELECT goods, quantity, cost
FROM costs
WHERE orders = (SELECT orders FROM dearest)
