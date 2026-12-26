WITH cleared AS (SELECT DISTINCT signup FROM CheckLog WHERE result='pass')
SELECT coalesce(round(1.0*count(c.signup)/count(*),2),0) AS share FROM Signup s LEFT JOIN cleared c ON c.signup=s.id;
