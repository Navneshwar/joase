SELECT member_id
FROM Contact
WHERE member_id NOT IN (SELECT member_id FROM Address)
UNION
SELECT member_id
FROM Address
WHERE member_id NOT IN (SELECT member_id FROM Contact)
ORDER BY member_id;
