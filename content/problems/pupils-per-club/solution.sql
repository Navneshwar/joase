SELECT c.title, COUNT(p.id) AS pupils
FROM Club c
LEFT JOIN Pupil p ON p.club_id = c.id
GROUP BY c.id, c.title
ORDER BY pupils DESC, c.title;
