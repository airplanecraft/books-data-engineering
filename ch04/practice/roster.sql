SELECT r.student, s.task, s.state
FROM roster AS r
LEFT JOIN submissions AS s ON r.student = s.student
ORDER BY r.student, s.task
