SELECT substr(day,1,7) AS month,zone,count(zone) AS tickets,sum(state='paid') AS paid_tickets,
 sum(coins) AS coins,sum(CASE WHEN state='paid' THEN coins ELSE 0 END) AS paid_coins FROM Drawer GROUP BY month,zone;
