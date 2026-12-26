SELECT STRFTIME('%Y-%m', day) AS month,
       COUNT(*) AS parcels,
       COUNT(customer_id) AS customers
FROM Parcel
WHERE value > 20
GROUP BY month;
