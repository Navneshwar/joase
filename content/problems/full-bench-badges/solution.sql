WITH first_visits AS (
    SELECT member, bench, min(seq) AS seq
    FROM Tryout
    GROUP BY member, bench
), progress AS (
    SELECT member, seq, count(*) OVER (PARTITION BY member ORDER BY seq) AS covered
    FROM first_visits
)
SELECT member, seq FROM progress
WHERE covered = (SELECT count(*) FROM Bench);
