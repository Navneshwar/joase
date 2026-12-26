SELECT id, title, review, score
FROM Play
WHERE id % 2 = 1 AND review <> 'boring'
ORDER BY score DESC;
