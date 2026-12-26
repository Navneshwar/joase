WITH tallies AS (SELECT member,count(DISTINCT day) AS slips FROM Entry
 WHERE day>='2026-03-01' AND day<'2026-04-01' GROUP BY member)
SELECT slips,count(*) AS members FROM tallies GROUP BY slips;
