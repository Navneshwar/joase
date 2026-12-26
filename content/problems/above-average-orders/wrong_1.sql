SELECT order_id FROM OrderLine GROUP BY order_id HAVING MAX(units) > AVG(units)
