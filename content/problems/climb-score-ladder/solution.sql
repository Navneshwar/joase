SELECT id, dense_rank() OVER (ORDER BY points DESC) AS position FROM Climb;
