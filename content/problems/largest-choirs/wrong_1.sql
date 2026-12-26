SELECT project_id FROM Helper GROUP BY project_id ORDER BY COUNT(*) DESC, project_id LIMIT 1
