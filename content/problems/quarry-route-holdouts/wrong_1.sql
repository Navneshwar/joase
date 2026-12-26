SELECT m.id FROM Member m LEFT JOIN Run t ON t.member=m.id
WHERE t.member IS NULL;
