SELECT member_id, MIN(visit_date) AS first_visit
FROM Visit
GROUP BY member_id;
