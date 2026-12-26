SELECT c.left_name, c.sign, c.right_name,
       CASE WHEN c.sign = '>' AND a.value > b.value THEN 'true'
            WHEN c.sign = '<' AND a.value < b.value THEN 'true'
            WHEN c.sign = '=' AND a.value = b.value THEN 'true'
            ELSE 'false' END AS verdict
FROM Claim c
JOIN Thing a ON a.name = c.left_name
JOIN Thing b ON b.name = c.right_name;
