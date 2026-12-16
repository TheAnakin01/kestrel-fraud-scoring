CREATE TABLE transactions(
    id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    step int NOT NULL,
    type_ text NOT NULL,
    amount NUMERIC NOT NULL,
    nameOrig VARCHAR NOT NULL,
    oldbalanceOrg NUMERIC NOT NULL,
    newbalanceOrig NUMERIC NOT NULL,
    nameDest VARCHAR NOT NULL,
    oldbalanceDest NUMERIC NOT NULL,
    newbalanceDest NUMERIC NOT NULL,
    isFraud BOOLEAN NOT NULL,
    isFlaggedFraud BOOLEAN NOT NULL
);