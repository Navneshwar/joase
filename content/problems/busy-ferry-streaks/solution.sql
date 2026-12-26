WITH busy AS (SELECT *,julianday(day)-row_number() OVER (ORDER BY day) AS island FROM Gate WHERE crowd>=40),
 sized AS (SELECT *,count(*) OVER (PARTITION BY island) AS length FROM busy)
SELECT day,crowd FROM sized WHERE length>=3;
