SELECT paid_on,
       SUM(CASE WHEN payment_id % 2 = 1 THEN amount ELSE 0 END) AS odd_sum,
       SUM(CASE WHEN amount % 2 = 0 THEN amount ELSE 0 END) AS even_sum
FROM Payments
GROUP BY paid_on
ORDER BY paid_on;
