WITH runs AS (
    -- The number of failures so far stays the same during one run.
    SELECT player, result,
           SUM(result = 'loss') OVER (PARTITION BY player ORDER BY day) AS run
    FROM Duel
), lengths AS (
    SELECT player, run, SUM(result = 'win') AS wins
    FROM runs
    GROUP BY player, run
)
SELECT player, MAX(wins) AS best
FROM lengths
GROUP BY player
