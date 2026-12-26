SELECT l.day,round(avg(l.status='stopped'),2) AS stopped_share FROM Lift l
JOIN Badge r ON r.id=l.rider JOIN Badge p ON p.id=l.pilot
WHERE r.blocked=0 AND p.blocked=0 AND l.day BETWEEN '2026-03-01' AND '2026-03-03' GROUP BY l.day;
