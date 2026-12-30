SELECT leader_id, partner_id
FROM Dances
GROUP BY leader_id, partner_id
HAVING COUNT(*) >= 3;
