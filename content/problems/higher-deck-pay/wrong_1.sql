SELECT c.id FROM Crew c
JOIN Crew boss ON boss.id = c.lead
WHERE c.pay >= boss.pay;
