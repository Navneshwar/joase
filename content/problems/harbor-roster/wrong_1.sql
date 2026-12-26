SELECT b.id, b.label, p.pier
FROM Boat b JOIN Berth p ON p.boat = b.id;
