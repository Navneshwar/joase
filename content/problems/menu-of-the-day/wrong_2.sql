SELECT day, COUNT(dish) AS amount, GROUP_CONCAT(DISTINCT dish ORDER BY dish) AS dishes
FROM Dish
GROUP BY day
ORDER BY day;
