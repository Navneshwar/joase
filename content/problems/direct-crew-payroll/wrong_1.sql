SELECT b.id, count(*) AS reports, round(avg(b.pay)) AS mean_pay
FROM Crew b JOIN Crew c ON c.lead=b.id GROUP BY b.id;
