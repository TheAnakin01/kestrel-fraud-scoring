# Kestrel: fraud scoring on PaySim

A small end-to-end project: load 6.3 million simulated bank transactions into PostgreSQL, analyse them with SQL, train fraud models in Python, choose an alert cut-off by cost, and serve the model through a tested API.

**Skills shown:** SQL (PostgreSQL), pandas, scikit-learn, XGBoost, imbalanced-data evaluation (recall, precision, PR-AUC), leakage checks, time-based validation, FastAPI, pytest, Git.

## Problem
Fraud is rare: 8,213 of 6,362,620 transactions (0.13%). A model that says "not fraud" every time is 99.87% accurate and catches nothing, so accuracy is the wrong score. This project predicts whether a TRANSFER or CASH_OUT is fraud and judges models by recall, precision and PR-AUC.

## Data
[PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) (synthetic, from Kaggle). Fraud occurs only in TRANSFER and CASH_OUT, so the model uses those 2,770,409 rows. The CSV is not in this repo.

## Approach
1. Loaded the CSV into PostgreSQL and checked the row count (6,362,620).
2. 15 SQL analysis queries (`sql/03_analysis.sql`): fraud by type, amount and hour.
3. Features view (`sql/04_features.sql`): hour of day, type, amount, old balances. I left out the new balances, the built-in `isFlaggedFraud` column and account names, because they are not known when the decision must be made or are not useful.
4. **Time-based split:** steps up to 600 train (2,726,859 rows, 6,613 frauds), later steps test (43,550 rows, 1,600 frauds).
5. Models: logistic regression (class weights and undersampling), decision tree, XGBoost.

## Results (test set)

| Model | PR-AUC | Recall at precision >= 0.5 |
|---|---|---|
| Logistic, class weights | 0.574 | 0.491 |
| Logistic, undersampled | 0.649 | 0.639 |
| Decision tree (depth 6) | 0.796 | 0.863 |
| XGBoost, all features | 0.974 | 0.996 |
| XGBoost, without `amount` and `oldbalanceorg` | 0.522 | 0.495 |
| One-line rule (see below) | 0.988 | 0.999 |

A model with no skill scores about 0.037 PR-AUC on this test set. These are single runs on one split.

**Cut-off by cost.** With made-up costs, the best cut-off changes with the cost ratio:
- A miss costs 100x a false alarm: best cut-off 0.05 (cost 2,342, against 160,000 for doing nothing).
- A miss costs 10x a false alarm: best cut-off 0.5.

The API uses 0.5, which assumes a 10x ratio. The real ratio would have to come from a bank.

## What I found (limits)
- **PaySim has a one-line shortcut.** 97.8% of frauds empty the sender's account (`amount` equals `oldbalanceorg`) and no normal transaction does. Another 145 frauds sit at exactly 10,000,000, which looks like a cap in the simulator.
- **A hand-written rule matches XGBoost.** "Emptied, or exactly 10,000,000" scores PR-AUC 0.988. I found the rule by looking at all the data, test rows included, so this comparison favours the rule.
- **Without those two columns, XGBoost drops to 0.522.** That is closer to what a model might learn from real behaviour, but I can't confirm it on real data.
- **Error analysis:** at cut-off 0.5, the full model misses 32 of 1,600 test frauds. 31 of them are small emptied cash-outs (median about 84,000).
- **Drift:** the fraud rate is about 0.24% in training and about 3.7% in the test period. I have not explained why.
- Scores here say how well a model finds PaySim's pattern, not how well it would catch real fraud.

## Run the API
```
pip install -r requirements.txt
python src/xgb_model.py          # trains and saves models/xgb.json
uvicorn src.api:app --reload
python -m pytest                 # 3 tests: valid request, bad type, negative amount
```
Example request to `POST /predict`:
```json
{"type_": "CASH_OUT", "amount": 50000, "oldbalanceorg": 50000, "oldbalancedest": 0, "hour_of_day": 4}
```
Returns `{"score": ..., "flagged": true/false}`. Invalid types and negative amounts return HTTP 422.

PostgreSQL password: set the `PGPASSWORD` environment variable. Never commit it.
