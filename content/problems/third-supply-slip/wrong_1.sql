WITH filed AS (SELECT *, row_number() OVER (PARTITION BY member ORDER BY id) AS pos FROM Entry)
SELECT member,id,units FROM filed WHERE pos=3;
