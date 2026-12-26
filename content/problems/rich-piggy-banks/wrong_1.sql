SELECT c.name, SUM(m.amount) AS balance
FROM Child c
JOIN Coin m ON m.piggy = c.piggy
GROUP BY c.piggy, c.name
HAVING SUM(m.amount) >= 1000;
