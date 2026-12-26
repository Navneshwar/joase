SELECT card, SUM(CASE WHEN action = 'sell' THEN price ELSE -price END) AS profit
FROM Trade
GROUP BY card;
