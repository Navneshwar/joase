WITH placed AS (
    SELECT name, camp, ROW_NUMBER() OVER (PARTITION BY camp ORDER BY name) AS place
    FROM Guest
)
SELECT MAX(CASE WHEN camp = 'East' THEN name END) AS east,
       MAX(CASE WHEN camp = 'North' THEN name END) AS north,
       MAX(CASE WHEN camp = 'West' THEN name END) AS west
FROM placed
GROUP BY place
