import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import load_features, make_xy, recall_at_precision

N_NORMAL = 132260
SEED = 0


def main():
    df = load_features()
    train = df[df["is_train"]]
    test = df[~df["is_train"]]

    frauds = train[train["isfraud"]]
    normal = train[~train["isfraud"]].sample(n=N_NORMAL, random_state=SEED)
    train_small = pd.concat([frauds, normal])

    X_small, y_small = make_xy(train_small)
    X_test, y_test = make_xy(test)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_small, y_small)
    scores = model.predict_proba(X_test)[:, 1]
    print("PR-AUC:", average_precision_score(y_test, scores))
    print("recall at precision >= 0.5:", recall_at_precision(y_test, scores))


if __name__ == "__main__":
    main()