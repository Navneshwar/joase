SELECT DISTINCT p.pier, b.label FROM Boat b LEFT JOIN Berth p ON p.boat=b.id;
