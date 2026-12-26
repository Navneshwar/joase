SELECT DISTINCT a.id
FROM Seat a
JOIN Seat b ON ABS(a.id - b.id) = 1
WHERE a.free = 1 AND b.free = 1
ORDER BY a.id;
