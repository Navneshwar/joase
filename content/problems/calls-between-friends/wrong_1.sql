SELECT from_id, to_id, COUNT(*), SUM(seconds) FROM Call GROUP BY from_id, to_id
