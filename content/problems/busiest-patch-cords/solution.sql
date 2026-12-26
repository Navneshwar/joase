WITH ends AS (SELECT a AS socket FROM Tie UNION ALL SELECT b FROM Tie),
 counts AS (SELECT socket,count(*) AS cords FROM ends GROUP BY socket)
SELECT socket,cords FROM counts WHERE cords=(SELECT max(cords) FROM counts);
