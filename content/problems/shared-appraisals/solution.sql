SELECT coalesce(sum(p.new),0) AS total FROM Plot p
WHERE EXISTS (SELECT 1 FROM Plot q WHERE q.id<>p.id AND q.old=p.old)
 AND NOT EXISTS (SELECT 1 FROM Plot q WHERE q.id<>p.id AND q.x=p.x AND q.y=p.y);
