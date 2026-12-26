SELECT course
FROM Signup
GROUP BY course
HAVING COUNT(*) >= 5;
