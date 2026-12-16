SELECT isfraud,
       COUNT(*) AS total,
       COUNT(*) FILTER (WHERE amount = oldbalanceorg) AS emptied
FROM features
GROUP BY isfraud;

SELECT COUNT(*) AS not_emptied,
       COUNT(*) FILTER (WHERE amount = 10000000) AS at_cap
FROM features
WHERE isfraud AND amount <> oldbalanceorg;

SELECT isfraud, COUNT(*)
FROM features
WHERE amount = 10000000
GROUP BY isfraud;