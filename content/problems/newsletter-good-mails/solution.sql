WITH Parts AS (
  SELECT reader_id, email,
         SUBSTR(email, 1, INSTR(email, '@') - 1) AS person,
         SUBSTR(email, INSTR(email, '@') + 1) AS place
  FROM Readers
  WHERE email LIKE '%_@_%.com'
)
SELECT reader_id, email
FROM Parts
WHERE person <> ''
  AND person NOT GLOB '*[^A-Za-z0-9_]*'
  AND LENGTH(place) > 4
  AND SUBSTR(place, 1, LENGTH(place) - 4) NOT GLOB '*[^A-Za-z]*'
ORDER BY reader_id;
