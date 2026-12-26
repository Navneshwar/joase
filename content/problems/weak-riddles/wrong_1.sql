SELECT id
FROM Riddle
WHERE likes / (likes + dislikes) < 0.6
ORDER BY id;
