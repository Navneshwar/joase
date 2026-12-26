SELECT model,max(CASE WHEN month='2026-01' THEN units END) AS jan,
 max(CASE WHEN month='2026-02' THEN units END) AS feb,
 max(CASE WHEN month='2026-03' THEN units END) AS mar FROM Batch GROUP BY model;
