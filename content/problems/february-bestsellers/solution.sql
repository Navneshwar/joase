SELECT p.name, SUM(o.units) AS units
FROM Plant p
JOIN PlantOrder o ON o.plant_id = p.id
WHERE o.day >= '2026-02-01' AND o.day < '2026-03-01'
GROUP BY p.id, p.name
HAVING SUM(o.units) >= 100;
