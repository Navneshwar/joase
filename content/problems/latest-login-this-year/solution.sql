SELECT user_id, MAX(at) AS last_login
FROM Login
WHERE at >= '2026-01-01' AND at < '2027-01-01'
GROUP BY user_id;
