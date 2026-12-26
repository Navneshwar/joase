WITH placed AS (
 SELECT *, rank() OVER (PARTITION BY wall ORDER BY points DESC) AS place FROM Climb
) SELECT wall, id, points FROM placed WHERE place<=3;
