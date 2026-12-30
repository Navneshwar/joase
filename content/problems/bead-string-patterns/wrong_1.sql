SELECT string_id, beads, colour,
       beads LIKE '%ATG%' AS has_start,
       (beads LIKE '%TAA' OR beads LIKE '%TAG' OR beads LIKE '%TGA') AS has_stop,
       beads LIKE '%ATAT%' AS has_atat,
       beads LIKE '%GGG%' AS has_ggg
FROM Strings
ORDER BY string_id;
