SELECT seat, CASE WHEN seat%2=0 THEN lag(guest) OVER w
 ELSE lead(guest,1,guest) OVER w END AS guest FROM Stool WINDOW w AS (ORDER BY seat);
