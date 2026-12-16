-- SELECT COUNT(*) FROM transactions;

--SELECT step, COUNT(*)
--FROM transactions
--GROUP BY step;

--SELECT MIN(step), MAX(step) ,COUNT(DISTINCT step)
--FROM transactions;

--SELECT type_, COUNT(*)
--FROM transactions
--WHERE isFraud is TRUE 
--GROUP by type_;

--SELECT isFlaggedFraud, isFraud, COUNT(*)
--FROM transactions
--GROUP by isFlaggedFraud, isFraud;

--SELECT isFraud, MIN(amount), MAX(amount), ROUND(AVG(amount), 2)
--FROM transactions
--GROUP BY isFraud;

--SELECT isFraud, COUNT(*)
--FROM transactions
--WHERE amount = 10000000 and isFraud is TRUE
--GROUP by isFraud;

--SELECT step, type_, amount, nameorig, oldbalanceorg, newbalanceorig, nameDest
--FROM transactions
--WHERE isFraud = true AND amount = 10000000
--LIMIT 5;

--SELECT isFraud,COUNT(*)
--FROM transactions
--WHERE oldbalanceOrg - amount <> newbalanceOrig AND type_ IN ('TRANSFER', 'CASH_OUT')
--GROUP BY isFraud;

--SELECT step % 24 AS hour, ROUND(100 * AVG(isFraud::int), 3) AS fraud_pct ,COUNT(*)
--FROM transactions
--GROUP BY step % 24 ORDER BY hour;

--SELECT isFraud,
--    COUNT(*) AS total, 
--    COUNT(*) FILTER (WHERE newbalanceDest = oldbalanceDest) AS dest_unchanged
--FROM transactions
--WHERE type_ IN ('TRANSFER', 'CASH_OUT')
--GROUP BY isFraud;

--SELECT
  --  COUNT(*) AS total,
  --  COUNT(DISTINCT nameorig),
  --  COUNT(DISTINCT nameDest)
--FROM transactions;

SELECT step <= 600 AS is_train,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE isFraud) AS frauds
FROM transactions
GROUP BY step <= 600;

