WITH load AS (
 SELECT slot, sum(mass) OVER (ORDER BY slot) AS aboard FROM Crate
) SELECT slot FROM load WHERE aboard<=25 ORDER BY slot DESC LIMIT 1;
