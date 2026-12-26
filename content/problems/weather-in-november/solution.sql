SELECT v.name,
       CASE WHEN AVG(r.degrees) <= 15 THEN 'Cold'
            WHEN AVG(r.degrees) >= 25 THEN 'Hot'
            ELSE 'Warm' END AS weather
FROM Valley v
JOIN Reading r ON r.valley_id = v.id
WHERE r.day LIKE '2026-11-%'
GROUP BY v.id, v.name;
