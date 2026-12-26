SELECT DISTINCT b.id, b.name FROM Buyer b JOIN Sale s ON s.buyer_id = b.id WHERE s.item IN ('tea', 'honey') AND s.item <> 'milk' ORDER BY b.id
