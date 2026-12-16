import os 
import json
from sklearn.metrics import average_precision_score
from xgboost import XGBClassifier

from common import load_features, make_xy, recall_at_precision


def main():
    df = load_features()
    train = df[df["is_train"]]
    test = df[~df["is_train"]]
    X_train, y_train = make_xy(train)
    X_test, y_test = make_xy(test)
    rule = (X_test["amount"] == X_test["oldbalanceorg"]) | (X_test["amount"] == 10_000_000)
    print("RULE PR-AUC:", average_precision_score(y_test, rule.astype(int)))
    print("RULE recall at precision >= 0.5:", recall_at_precision(y_test, rule.astype(int)))
    
    SPW = (~y_train).sum() / y_train.sum()            
    model = XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1,
                          scale_pos_weight=SPW, random_state=0)
    model.fit(X_train, y_train)
    os.makedirs("models", exist_ok=True)
    model.save_model("models/xgb.json")
    with open("models/columns.json", "w") as f:
        json.dump(list(X_train.columns), f)
    scores = model.predict_proba(X_test)[:, 1]
    print("PR-AUC:", average_precision_score(y_test, scores))
    print("recall at precision >= 0.5:", recall_at_precision(y_test, scores))
    print(sorted(zip(model.feature_importances_, X_train.columns), reverse=True))

    fraud_total = y_test.sum()
    for cutoff in [0.9, 0.5, 0.2, 0.05, 0.02, 0.01]:
        flagged = scores >= cutoff
        caught = (flagged & y_test).sum()
        missed = fraud_total - caught
        false_alarms = flagged.sum() - caught
        print(cutoff, "cost:", missed * 10 + false_alarms * 1)

    missed = test[(scores < 0.5) & y_test.to_numpy()]
    print("missed frauds:", len(missed))
    print(missed[["type_", "amount", "oldbalanceorg", "hour_of_day"]].head(10))

    print("emptied among missed:", (missed["amount"] == missed["oldbalanceorg"]).sum())
    print(missed["amount"].describe())

if __name__ == "__main__":
    main()