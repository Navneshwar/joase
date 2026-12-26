SELECT m.id FROM Member m
LEFT JOIN Loan l ON l.member = m.id
WHERE l.ticket IS NOT NULL;
