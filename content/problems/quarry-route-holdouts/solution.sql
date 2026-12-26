SELECT m.id FROM Member m LEFT JOIN Run t ON t.member=m.id AND t.route='Quarry'
WHERE t.member IS NULL;
