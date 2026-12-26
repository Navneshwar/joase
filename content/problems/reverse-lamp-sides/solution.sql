UPDATE Lamp SET side=CASE side WHEN 'L' THEN 'R' WHEN 'R' THEN 'L' ELSE side END;
