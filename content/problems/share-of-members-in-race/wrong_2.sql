SELECT race_id, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Member), 2) AS percent
FROM Entry
GROUP BY race_id
ORDER BY percent DESC, race_id DESC;
