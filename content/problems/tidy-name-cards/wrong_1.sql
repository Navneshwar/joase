SELECT id, UPPER(SUBSTR(name, 1, 1)) || LOWER(SUBSTR(name, 1)) AS name
FROM Card
ORDER BY id;
