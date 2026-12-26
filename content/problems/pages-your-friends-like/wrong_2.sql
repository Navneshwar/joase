WITH pairs AS (
    SELECT one AS member, two AS friend FROM Friend
    UNION ALL
    SELECT two, one FROM Friend
)
SELECT p.member, l.page, COUNT(*) AS friends
FROM pairs AS p
JOIN Likes AS l ON l.member = p.friend
LEFT JOIN Likes AS own ON own.member = p.member AND own.page = l.page
GROUP BY p.member, l.page
