SELECT card, SUM(CASE WHEN action = 'sell' THEN price ELSE 0 END) AS profit
FROM Trade
GROUP BY card;
