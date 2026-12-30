WITH Totals AS (
  SELECT CASE
           WHEN SUBSTR(s.sold_on, 6, 2) IN ('12', '01', '02') THEN 'Winter'
           WHEN SUBSTR(s.sold_on, 6, 2) IN ('03', '04', '05') THEN 'Spring'
           WHEN SUBSTR(s.sold_on, 6, 2) IN ('06', '07', '08') THEN 'Summer'
           ELSE 'Fall'
         END AS season,
         g.shelf, SUM(s.amount) AS pieces, SUM(s.amount * s.price) AS income
  FROM Sales s
  JOIN Goods g ON g.item_id = s.item_id
  GROUP BY 1, g.shelf
),
Ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY season ORDER BY pieces DESC, income DESC, shelf) AS place
  FROM Totals
)
SELECT season, shelf, pieces, income
FROM Ranked
WHERE place = 1
ORDER BY season;
