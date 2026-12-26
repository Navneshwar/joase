SELECT tutor_id, COUNT(subject_id) AS subjects
FROM Lesson
GROUP BY tutor_id;
