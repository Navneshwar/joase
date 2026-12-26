SELECT s.job, round(avg(DISTINCT w.years), 2) AS mean_years
FROM Shift s JOIN Worker w ON w.id=s.worker GROUP BY s.job;
