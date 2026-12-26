SELECT card, SUM(CASE WHEN action = 'buy' THEN price ELSE -price END) AS profit
FROM Trade
GROUP BY card;
