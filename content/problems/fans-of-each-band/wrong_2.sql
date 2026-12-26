SELECT band_id, SUM(person_id) AS fans
FROM Fan
GROUP BY band_id
ORDER BY band_id;
