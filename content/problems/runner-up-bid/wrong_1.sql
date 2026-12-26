SELECT max(points) AS points FROM Bid WHERE points <= (SELECT max(points) FROM Bid);
