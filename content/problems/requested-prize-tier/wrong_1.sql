WITH ranked AS (SELECT points, rank() OVER (ORDER BY points DESC) AS tier FROM Climb)
SELECT max(points) AS points FROM ranked WHERE tier=(SELECT n FROM Target);
