WITH numbered AS (
    SELECT seller, item, ROW_NUMBER() OVER (PARTITION BY seller ORDER BY day) AS place
    FROM Sale
)
SELECT s.id AS seller, CASE WHEN i.brand = s.favourite THEN 'yes' ELSE 'no' END AS matches
FROM Seller AS s
LEFT JOIN numbered AS n ON n.seller = s.id AND n.place = 2
LEFT JOIN Item AS i ON i.id = n.item
