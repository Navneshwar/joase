SELECT guest_id,
       ROUND(AVG(CASE WHEN kind = 'trial' THEN minutes ELSE 0 END), 2) AS trial_average,
       ROUND(AVG(CASE WHEN kind = 'member' THEN minutes END), 2) AS member_average
FROM GymDays
GROUP BY guest_id
HAVING SUM(kind = 'trial') > 0 AND SUM(kind = 'member') > 0
ORDER BY guest_id;
