SELECT boss.id FROM Crew boss JOIN Crew c ON c.lead = boss.id
GROUP BY boss.id HAVING count(*) >= 5;
