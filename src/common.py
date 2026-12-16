import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sklearn.metrics import (
    precision_recall_curve,
)

DROP_COLS = ["id", "is_train", "isfraud"]

def load_features():
    url = URL.create(
        "postgresql+psycopg",
        username="postgres",
        password=os.environ["PGPASSWORD"],
        host="localhost",
        port=5432,
        database="paysim",
    )
    return pd.read_sql("SELECT * FROM features", create_engine(url))


def make_xy(part):
    X = pd.get_dummies(part.drop(columns=DROP_COLS), columns=["type_"])
    y = part["isfraud"]
    return X, y

def recall_at_precision(y_true, scores, min_precision=0.5):
    precision, recall, _ = precision_recall_curve(y_true, scores)
    return recall[precision >= min_precision].max()