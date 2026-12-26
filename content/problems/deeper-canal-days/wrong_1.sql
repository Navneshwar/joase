SELECT g.day FROM Gauge g JOIN Gauge prev
ON prev.day = date(g.day, '-1 day')
WHERE g.depth >= prev.depth;
