SELECT band_id, COUNT(*) AS fans
FROM Fan
GROUP BY band_id
ORDER BY fans, band_id DESC;
