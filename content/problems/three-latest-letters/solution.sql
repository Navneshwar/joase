WITH Numbered AS (
    SELECT id, day, friend_id,
           ROW_NUMBER() OVER (PARTITION BY friend_id ORDER BY day DESC) AS place
    FROM Letter
)
SELECT f.name, f.id AS friend_id, n.id AS letter_id, n.day
FROM Numbered n
JOIN Friend f ON f.id = n.friend_id
WHERE n.place <= 3
ORDER BY f.name, f.id, n.day DESC;
