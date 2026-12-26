SELECT id, UPPER(SUBSTR(name, 1, 1)) || SUBSTR(name, 2) AS name
FROM Card
ORDER BY id;
