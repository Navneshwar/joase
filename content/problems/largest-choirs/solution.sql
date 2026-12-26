SELECT project_id
FROM Helper
GROUP BY project_id
HAVING COUNT(*) = (
    SELECT COUNT(*)
    FROM Helper
    GROUP BY project_id
    ORDER BY COUNT(*) DESC
    LIMIT 1
);
