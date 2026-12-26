SELECT DISTINCT owner_id AS id
FROM PhotoView
WHERE owner_id = viewer_id
ORDER BY id DESC;
