WITH ordered AS (SELECT *,row_number() OVER (PARTITION BY model ORDER BY month DESC) AS pos FROM Batch)
SELECT model,month,units FROM ordered WHERE pos=1;
