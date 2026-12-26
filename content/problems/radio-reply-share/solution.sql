SELECT m.id, round(avg(CASE WHEN p.status = 'ok' THEN 1.0 ELSE 0 END), 2) AS share
FROM Member m LEFT JOIN Reply p ON p.member = m.id GROUP BY m.id;
