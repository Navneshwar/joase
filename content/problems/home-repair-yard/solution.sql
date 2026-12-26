SELECT worker,yard FROM Posting p WHERE main='Y' OR NOT EXISTS
 (SELECT 1 FROM Posting WHERE worker=p.worker AND yard<>p.yard);
