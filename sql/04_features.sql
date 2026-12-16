CREATE VIEW features AS 
SELECT id,
    step % 24 AS hour_of_day
    ,type_,amount,oldbalanceOrg,oldbalanceDest,isFraud,
    step <= 600 AS is_train
FROM transactions
WHERE type_ IN ('TRANSFER' ,'CASH_OUT');

SELECT COUNT(*) FROM features;

SELECT is_train,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE isFraud) AS frauds
FROM features
GROUP BY is_train;

SELECT isFraud,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE oldbalanceDest = 0) AS dest_empty
FROM features
GROUP BY isFraud;