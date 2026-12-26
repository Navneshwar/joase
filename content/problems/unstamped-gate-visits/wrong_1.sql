SELECT v.guest, count(*) AS unstamped FROM Visit v
LEFT JOIN Stamp s ON v.id=s.visit WHERE s.visit IS NOT NULL GROUP BY v.guest;
