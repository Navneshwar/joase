SELECT id, title, review, score
FROM Play
WHERE id % 2 = 0 AND review <> 'boring'
ORDER BY score DESC;
