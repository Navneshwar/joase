SELECT reader_id, email
FROM Readers
WHERE email LIKE '%@%.com'
ORDER BY reader_id;
