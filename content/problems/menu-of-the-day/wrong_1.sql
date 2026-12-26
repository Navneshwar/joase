SELECT day, COUNT(DISTINCT dish) AS amount, GROUP_CONCAT(dish ORDER BY dish) AS dishes
FROM Dish
GROUP BY day
ORDER BY day;
