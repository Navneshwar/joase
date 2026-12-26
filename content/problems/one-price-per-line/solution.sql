SELECT id, 'market' AS shop, market AS price FROM Flower WHERE market IS NOT NULL
UNION ALL
SELECT id, 'kiosk', kiosk FROM Flower WHERE kiosk IS NOT NULL
UNION ALL
SELECT id, 'online', online FROM Flower WHERE online IS NOT NULL;
