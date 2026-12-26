WITH Marked AS (
    SELECT number, number - ROW_NUMBER() OVER (ORDER BY number) AS run
    FROM Page
)
SELECT MIN(number) AS first_page, MAX(number) AS last_page
FROM Marked
GROUP BY run
ORDER BY first_page;
