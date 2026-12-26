SELECT m.id, g.coins FROM Member m LEFT JOIN GrantLog g ON g.member = m.id
WHERE g.coins < 40 OR g.coins IS NULL;
