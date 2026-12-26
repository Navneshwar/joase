SELECT h.name, COALESCE(SUM(k.distance), 0) AS total
FROM Hiker h
LEFT JOIN Hike k ON k.hiker_id = h.id
GROUP BY h.id, h.name
ORDER BY total DESC, h.name;
