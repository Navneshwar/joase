SELECT word,
       ROUND(AVG(stars * 1.0 / place), 2) AS quality,
       ROUND(AVG(stars <= 3) * 100, 2) AS poor_percent
FROM Lookup
GROUP BY word;
