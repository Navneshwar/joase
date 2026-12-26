WITH Summary AS (
    SELECT order_id, MAX(units) AS largest, AVG(units) AS average
    FROM OrderLine
    GROUP BY order_id
)
SELECT order_id
FROM Summary
WHERE largest >= (SELECT MAX(average) FROM Summary);
