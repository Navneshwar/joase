SELECT band_id, COUNT(*) AS fans
FROM Fan
GROUP BY band_id
ORDER BY band_id;
