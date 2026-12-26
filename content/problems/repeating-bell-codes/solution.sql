WITH history AS (
 SELECT code, lag(code) OVER w AS a, lag(code,2) OVER w AS b
 FROM Bell WINDOW w AS (ORDER BY seq)
) SELECT DISTINCT code FROM history WHERE code=a AND code=b;
