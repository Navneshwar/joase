SELECT name
FROM Guest
WHERE invited_by <> 2 OR invited_by IS NULL;
