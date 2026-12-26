SELECT member_id, MAX(visit_date) AS first_visit
FROM Visit
GROUP BY member_id;
