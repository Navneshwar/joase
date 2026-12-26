WITH numbered AS (
    SELECT member, task, began, ended,
           ROW_NUMBER() OVER (PARTITION BY member ORDER BY began DESC) AS place,
           COUNT(*) OVER (PARTITION BY member) AS tasks
    FROM Work
)
SELECT member, task, began, ended
FROM numbered
WHERE place = 2 OR tasks = 1
