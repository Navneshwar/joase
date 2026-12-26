SELECT s.ticket, w.label, s.units FROM Sale s
JOIN Ware w ON w.id = s.ticket;
