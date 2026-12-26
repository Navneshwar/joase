WITH hits AS (SELECT artist,count(*) AS hits FROM Spin WHERE place<=10 GROUP BY artist),
 ranked AS (SELECT artist,dense_rank() OVER (ORDER BY hits DESC) AS place FROM hits)
SELECT artist,place FROM ranked WHERE place<=5;
