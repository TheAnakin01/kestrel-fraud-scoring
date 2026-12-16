import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create(
    "postgresql+psycopg",
    username="postgres",
    password=os.environ["PGPASSWORD"],
    host="localhost",
    port=5432,
    database="paysim",
)
engine = create_engine(url)

df = pd.read_sql("SELECT * FROM features", engine)
train = df[df["is_train"]]
test = df[~df["is_train"]]

y_train = train["isfraud"]
y_test = test["isfraud"]


X_train = train.drop(columns=["id", "is_train", "isfraud"])
X_test = test.drop(columns=["id", "is_train", "isfraud" ])


X_train = pd.get_dummies(X_train, columns=["type_"])
X_test = pd.get_dummies(X_test, columns=["type_"])
print(X_train.columns)
print(X_test.columns)