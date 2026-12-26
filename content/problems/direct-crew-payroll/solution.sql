SELECT b.id, count(*) AS reports, round(avg(c.pay)) AS mean_pay
FROM Crew b JOIN Crew c ON c.lead=b.id GROUP BY b.id;
