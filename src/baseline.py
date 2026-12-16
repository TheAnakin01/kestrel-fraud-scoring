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


def recall_at_precision(y_true, scores, min_precision=MIN_PRECISION):
    precision, recall, _ = precision_recall_curve(y_true, scores)
    return recall[precision >= min_precision].max()


def report(name, y_true, scores):
    print(f"--- {name} ---")
    print("PR-AUC:", average_precision_score(y_true, scores))
    print(f"recall at precision >= {MIN_PRECISION}:", recall_at_precision(y_true, scores))
    print("confusion matrix at 0.5:\n", confusion_matrix(y_true, scores >= 0.5))
    for t in CUTOFFS:
        pred_t = scores >= t
        print(t, recall_score(y_true, pred_t), precision_score(y_true, pred_t))


def main():
    df = load_features()
    train = df[df["is_train"]]
    test = df[~df["is_train"]]
    X_train, y_train = make_xy(train)
    X_test, y_test = make_xy(test)

    models = {
        "logistic": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")
        ),
        "tree": DecisionTreeClassifier(max_depth=6, class_weight="balanced", random_state=0),
    }
    for name, model in models.items():
        model.fit(X_train, y_train)
        scores = model.predict_proba(X_test)[:, 1]
        report(name, y_test, scores)


if __name__ == "__main__":
    main()