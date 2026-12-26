SELECT MAX(ticket) AS ticket
FROM (
    SELECT ticket
    FROM Raffle
    GROUP BY ticket
    HAVING COUNT(*) = 1
);
