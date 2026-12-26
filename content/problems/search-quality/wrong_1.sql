SELECT word,
       ROUND(AVG(stars / place), 2) AS quality,
       ROUND(AVG(stars < 3) * 100, 2) AS poor_percent
FROM Lookup
GROUP BY word;
