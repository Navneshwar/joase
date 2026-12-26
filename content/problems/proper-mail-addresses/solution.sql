SELECT id, name, mail
FROM Subscriber
WHERE mail GLOB '[a-zA-Z]*@post.com'
  AND SUBSTR(mail, 1, LENGTH(mail) - 9) NOT GLOB '*[^a-zA-Z0-9_.-]*';
