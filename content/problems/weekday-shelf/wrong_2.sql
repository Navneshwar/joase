SELECT g.kind,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '1' THEN b.amount ELSE 0 END) AS monday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '2' THEN b.amount ELSE 0 END) AS tuesday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '3' THEN b.amount ELSE 0 END) AS wednesday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '4' THEN b.amount ELSE 0 END) AS thursday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '5' THEN b.amount ELSE 0 END) AS friday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '6' THEN b.amount ELSE 0 END) AS saturday,
       SUM(CASE WHEN STRFTIME('%w', b.day) = '7' THEN b.amount ELSE 0 END) AS sunday
FROM Good AS g
LEFT JOIN Bought AS b ON b.good = g.id
GROUP BY g.kind
