SELECT id, rank() OVER (ORDER BY points DESC) AS position FROM Climb;
