SELECT s.toy_id, s.year AS first_year, s.units, s.price
FROM YearSale s
WHERE s.year = (
    SELECT MIN(year)
    FROM YearSale
    WHERE toy_id = s.toy_id
);
