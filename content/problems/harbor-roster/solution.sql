SELECT b.id, b.label, p.pier
FROM Boat b LEFT JOIN Berth p ON p.boat = b.id;
