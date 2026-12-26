WITH bands(band) AS (VALUES ('low'),('mid'),('high')),
 labeled AS (SELECT id,CASE WHEN pay<=30 THEN 'low' WHEN pay<=50 THEN 'mid' ELSE 'high' END AS band FROM Crew)
SELECT b.band,count(l.id) AS workers FROM bands b LEFT JOIN labeled l ON l.band=b.band GROUP BY b.band;
