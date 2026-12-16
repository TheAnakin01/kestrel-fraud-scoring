import json
from typing import Literal

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from xgboost import XGBClassifier


class Transaction(BaseModel):
    type_: Literal["CASH_OUT", "TRANSFER"]
    amount: float = Field(ge=0)
    oldbalanceorg: float = Field(ge=0)
    oldbalancedest: float = Field(ge=0)
    hour_of_day: int = Field(ge=0, le=23)


app = FastAPI()

model = XGBClassifier()
model.load_model("models/xgb.json")
with open("models/columns.json") as f:
    COLUMNS = json.load(f)
    CUTOFF = 0.5


@app.post("/predict")
def predict(tx: Transaction):
    row = {
        "hour_of_day": tx.hour_of_day,
        "amount": tx.amount,
        "oldbalanceorg": tx.oldbalanceorg,
        "oldbalancedest": tx.oldbalancedest,
        "type__CASH_OUT": int(tx.type_ == "CASH_OUT"),
        "type__TRANSFER": int(tx.type_ == "TRANSFER")   
    }
    X = pd.DataFrame([row])[COLUMNS]
    score = float(model.predict_proba(X)[0, 1])
    return {"score": score, "flagged": score >= CUTOFF}