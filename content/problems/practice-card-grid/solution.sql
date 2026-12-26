SELECT m.id AS member, c.id AS course, count(a.member) AS attempts
FROM Member m CROSS JOIN Course c
LEFT JOIN Attempt a ON a.member = m.id AND a.course = c.id
GROUP BY m.id, c.id;
