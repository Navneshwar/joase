SELECT c.name, SUM(m.amount) FROM Child c JOIN Coin m ON m.piggy = c.piggy WHERE m.amount > 1000 GROUP BY c.piggy, c.name
