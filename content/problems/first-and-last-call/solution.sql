WITH both AS (
    SELECT caller AS member, receiver AS other, at FROM Call
    UNION ALL
    SELECT receiver, caller, at FROM Call
), ends AS (
    SELECT member,
           FIRST_VALUE(other) OVER (PARTITION BY member, DATE(at) ORDER BY at) AS early,
           FIRST_VALUE(other) OVER (PARTITION BY member, DATE(at) ORDER BY at DESC) AS late
    FROM both
)
SELECT DISTINCT member
FROM ends
WHERE early = late
