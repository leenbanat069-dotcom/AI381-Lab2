from fastapi.testclient import TestClient

from src.app.main import app, model

client = TestClient(app)

VALID_CUSTOMER = {
    "tenure_months": 18,
    "monthly_fee": 75.0,
    "contract": "one-year",
    "internet_service": "fiber",
    "support_calls": 1,
}


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    health = response.json()

    assert health["status"] == "ok"
    assert health["model_version"]
    assert health["model"] == "logreg"
    assert health["mlflow_run_id"]


def test_predict_returns_probability():
    response = client.post("/predict", json=VALID_CUSTOMER)
    assert response.status_code == 200

    result = response.json()
    assert "churn_probability" in result
    assert 0.0 <= result["churn_probability"] <= 1.0


def test_model_is_loaded():
    assert model is not None
    assert hasattr(model, "predict_proba")


def test_invalid_input_is_rejected():
    invalid_customer = {
        **VALID_CUSTOMER,
        "tenure_months": -1,
    }
    response = client.post("/predict", json=invalid_customer)
    assert response.status_code == 422


def test_prediction_is_deterministic():
    first = client.post("/predict", json=VALID_CUSTOMER)
    second = client.post("/predict", json=VALID_CUSTOMER)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_missing_field_is_rejected():
    customer = VALID_CUSTOMER.copy()
    del customer["contract"]

    response = client.post("/predict", json=customer)
    assert response.status_code == 422


def test_metrics_endpoint_exposes_prometheus_metrics():
    client.post("/predict", json=VALID_CUSTOMER)
    response = client.get("/metrics")
    assert response.status_code == 200
    body = response.text
    assert "http_requests_total" in body
    assert "http_request_duration_seconds" in body
    assert "churn_prediction_probability" in body


def test_predict_accepts_monthly_charges_alias():
    payload = {
        "tenure_months": VALID_CUSTOMER["tenure_months"],
        "monthly_charges": VALID_CUSTOMER["monthly_fee"],
        "contract": VALID_CUSTOMER["contract"],
        "internet_service": VALID_CUSTOMER["internet_service"],
        "support_calls": VALID_CUSTOMER["support_calls"],
    }
    res_alias = client.post("/predict", json=payload)
    res_orig = client.post("/predict", json=VALID_CUSTOMER)
    assert res_alias.status_code == 200
    assert res_alias.json() == res_orig.json()

