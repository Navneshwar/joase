SELECT c.member_id FROM Contact c LEFT JOIN Address a ON a.member_id = c.member_id WHERE a.member_id IS NULL ORDER BY 1
