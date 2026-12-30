SELECT b.book_id, b.title, b.author, b.genre, b.year, COUNT(*) AS readers_now
FROM Books b
JOIN Loans l ON l.book_id = b.book_id
WHERE l.back_on IS NULL
GROUP BY b.book_id, b.title, b.author, b.genre, b.year, b.copies
HAVING COUNT(*) = b.copies
ORDER BY readers_now DESC, b.title;
