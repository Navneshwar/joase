SELECT id FROM Member m
WHERE NOT EXISTS (
    SELECT 1 FROM Drawer d
    WHERE NOT EXISTS (
        SELECT 1 FROM Checkout a WHERE a.member=m.id AND a.drawer=d.id
    )
);
