SELECT a.kiln, round(avg(b.tick - a.tick), 2) AS mean_ticks
FROM Pulse a JOIN Pulse b ON a.kiln = b.kiln AND a.load = b.load
WHERE a.phase = 'open' AND b.phase = 'close' GROUP BY a.kiln;
