DELETE FROM Contact AS c WHERE EXISTS
 (SELECT 1 FROM Contact earlier WHERE earlier.address=c.address AND earlier.id<c.id);
