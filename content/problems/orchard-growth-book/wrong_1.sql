WITH yearly AS (SELECT grove,yr,sum(kilos) AS kg FROM Harvest GROUP BY grove,yr),
 prior AS (SELECT *,lag(yr) OVER w AS last_yr,lag(kg) OVER w AS prev FROM yearly WINDOW w AS (PARTITION BY grove ORDER BY yr))
SELECT grove,yr,CASE WHEN prev IS NOT NULL THEN round(100.0*(kg-prev)/prev,2) END AS growth_pct FROM prior;
