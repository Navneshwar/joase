WITH starts AS (SELECT member,min(day) AS first_day FROM Entry GROUP BY member)
SELECT coalesce(round(avg(EXISTS (SELECT 1 FROM Entry e WHERE e.member=s.member AND e.day>s.first_day)),2),0) AS share FROM starts s;
