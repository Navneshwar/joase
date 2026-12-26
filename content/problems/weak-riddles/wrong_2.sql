SELECT id
FROM Riddle
WHERE likes * 1.0 / (likes + dislikes) <= 0.6
ORDER BY id;
