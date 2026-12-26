WITH shared AS (
    SELECT a.member AS one, b.member AS two
    FROM Heard AS a
    JOIN Heard AS b ON b.day = a.day AND b.song = a.song AND b.member > a.member
    GROUP BY a.member, b.member, a.day
    HAVING COUNT(DISTINCT a.song) >= 3
), fresh AS (
    SELECT one, two FROM shared
    EXCEPT
    SELECT one, two FROM Friend
)
SELECT one AS member, two AS suggestion FROM fresh
UNION
SELECT two, one FROM fresh
