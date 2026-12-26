SELECT id, name
FROM Buyer
WHERE id IN (SELECT buyer_id FROM Sale WHERE item = 'tea')
  AND id IN (SELECT buyer_id FROM Sale WHERE item = 'honey')
  AND id NOT IN (SELECT buyer_id FROM Sale WHERE item = 'milk')
ORDER BY id;
