from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)

GOOD = {"type_": "CASH_OUT", "amount": 50000, "oldbalanceorg": 50000,
        "oldbalancedest": 0, "hour_of_day": 4}


def test_valid_request_returns_score():
    r = client.post("/predict", json=GOOD)
    assert r.status_code == 200
    assert 0 <= r.json()["score"] <= 1


def test_bad_type_is_rejected():
    r = client.post("/predict", json={**GOOD, "type_": "PAYMENT"})
    assert r.status_code == 422

def test_negative_amount():
    r = client.post("/predict", json={**GOOD, "amount": -100})
    assert r.status_code == 422