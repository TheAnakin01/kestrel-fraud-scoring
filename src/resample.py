import os

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    precision_recall_curve,
    precision_score,
    recall_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import average_precision_score

CUTOFFS = [0.5, 0.2, 0.05, 0.01]
MIN_PRECISION = 0.5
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

def main():
    df = load_features()
    train = df[df["is_train"]]
    test = df[~df["is_train"]]
    frauds = train[train['isfraud']]
    normal = train[~train['isfraud']].sample(n = 132260, random_state=0)
    train_small = pd.concat([frauds, normal])
    X_small, y_small = make_xy(train_small)
    X_test, y_test = make_xy(test)
    
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_small, y_small)
    scores = model.predict_proba(X_test)[:, 1]
    print(average_precision_score(y_test, scores))

if __name__ == "__main__": main()