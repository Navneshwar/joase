SELECT p.name, SUM(o.units) AS units
FROM Plant p
JOIN PlantOrder o ON o.plant_id = p.id
GROUP BY p.id, p.name
HAVING SUM(o.units) >= 100;
