SELECT id + 1 AS id FROM Ticket WHERE id + 1 NOT IN (SELECT id FROM Ticket) AND id < (SELECT MAX(id) FROM Ticket) ORDER BY id
