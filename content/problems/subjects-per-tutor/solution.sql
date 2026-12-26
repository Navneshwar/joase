SELECT tutor_id, COUNT(DISTINCT subject_id) AS subjects
FROM Lesson
GROUP BY tutor_id;
