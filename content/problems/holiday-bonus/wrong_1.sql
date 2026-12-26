SELECT id,
       CASE WHEN id % 2 = 1 AND name NOT LIKE 'M%' THEN pay END AS bonus
FROM Clerk
ORDER BY id;
