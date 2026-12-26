SELECT c.id, CASE WHEN c.lead IS NULL THEN 'head' WHEN count(d.id)>0 THEN 'branch' ELSE 'tip' END AS kind
FROM Crew c LEFT JOIN Crew d ON d.lead=c.id GROUP BY c.id, c.lead;
