SELECT a.id FROM Sailor a JOIN Sailor b ON a.boss_id = b.id WHERE b.boss_id = 1 AND a.id <> 1
