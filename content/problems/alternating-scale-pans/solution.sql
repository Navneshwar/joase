WITH numbered AS (SELECT *,row_number() OVER (PARTITION BY day ORDER BY id) AS pos FROM Entry)
SELECT day,sum(CASE WHEN pos%2=1 THEN units ELSE 0 END) AS odd_units,
 sum(CASE WHEN pos%2=0 THEN units ELSE 0 END) AS even_units FROM numbered GROUP BY day;
