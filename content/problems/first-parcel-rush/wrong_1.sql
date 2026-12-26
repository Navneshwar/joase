WITH filed AS (SELECT *,row_number() OVER (PARTITION BY guest ORDER BY filed,id DESC) AS pos FROM Parcel)
SELECT coalesce(round(100.0*avg(wanted=filed),2),0) AS rush_pct FROM filed WHERE pos=1;
