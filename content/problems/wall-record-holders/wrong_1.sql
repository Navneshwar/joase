WITH placed AS (
 SELECT *, row_number() OVER (PARTITION BY wall ORDER BY points DESC) AS place FROM Climb
) SELECT wall, id, points FROM placed WHERE place=1;
