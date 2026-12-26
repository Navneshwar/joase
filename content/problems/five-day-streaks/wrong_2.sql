SELECT a.id, a.name FROM Account a JOIN Session s ON s.account_id = a.id GROUP BY a.id, a.name HAVING COUNT(DISTINCT s.day) >= 5 ORDER BY a.id
