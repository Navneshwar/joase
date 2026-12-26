WITH running AS (
    SELECT size, amount,
           SUM(amount) OVER (ORDER BY size) AS upto,
           SUM(amount) OVER () AS total
    FROM Jar
)
-- A middle bean lies in every jar that touches the half of all beans.
SELECT ROUND(AVG(size), 1) AS median
FROM running
WHERE upto * 2 >= total AND (upto - amount) * 2 <= total
