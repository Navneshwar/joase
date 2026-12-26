SELECT MIN(from_id, to_id) AS person1,
       MAX(from_id, to_id) AS person2,
       COUNT(*) AS calls,
       SUM(seconds) AS seconds
FROM Call
GROUP BY person1, person2;
