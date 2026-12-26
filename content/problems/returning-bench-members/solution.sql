SELECT count(*) AS returning_members FROM (
 SELECT member FROM Entry WHERE day>='2026-02-01' AND day<'2026-03-01' INTERSECT
 SELECT member FROM Entry WHERE day>='2026-03-01' AND day<'2026-04-01'
);
