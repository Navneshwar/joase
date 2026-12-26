SELECT number
FROM Phone
GROUP BY number
HAVING COUNT(*) >= 1;
