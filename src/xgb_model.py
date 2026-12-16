from sklearn.metrics import average_precision_score
from xgboost import XGBClassifier

from common import load_features, make_xy, recall_at_precision


def main():
    df = load_features()
    train = df[df["is_train"]]
    test = df[~df["is_train"]]
    X_train, y_train = make_xy(train)
    X_test, y_test = make_xy(test)

    SPW = (~y_train).sum() / y_train.sum()            
    model = XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1,
                          scale_pos_weight=SPW, random_state=0)
    model.fit(X_train, y_train)
    scores = model.predict_proba(X_test)[:, 1]
    print("PR-AUC:", average_precision_score(y_test, scores))
    print("recall at precision >= 0.5:", recall_at_precision(y_test, scores))
    print(sorted(zip(model.feature_importances_, X_train.columns), reverse=True))

if __name__ == "__main__":
    main()