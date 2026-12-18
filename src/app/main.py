import json
import time
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import AliasChoices, BaseModel, ConfigDict, Field

BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "artifacts" / "model.joblib"
METADATA_PATH = BASE_DIR / "artifacts" / "metadata.json"
metadata = json.loads(METADATA_PATH.read_text())
FEATURES = [
    "tenure_months",
    "monthly_charges",
    "support_calls",
    "contract",
    "internet_service",
]

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)
PREDICTION_PROBABILITY = Histogram(
    "churn_prediction_probability",
    "Predicted churn probability distribution",
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
)

app = FastAPI(title="AI381 Lab 3 Churn API")
model = joblib.load(MODEL_PATH)


@app.middleware("http")
async def record_metrics(request: Request, call_next):
    """Record request count and latency for Prometheus."""
    start = time.perf_counter()
    status = "500"
    try:
        response = await call_next(request)
        status = str(response.status_code)
        return response
    finally:
        elapsed = time.perf_counter() - start
        path = request.url.path
        REQUEST_LATENCY.labels(method=request.method, path=path).observe(elapsed)
        REQUEST_COUNT.labels(method=request.method, path=path, status=status).inc()


class CustomerInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tenure_months: int = Field(ge=0)
    monthly_fee: float = Field(
        ge=0,
        validation_alias=AliasChoices("monthly_fee", "monthly_charges"),
    )
    contract: str = Field(min_length=1)
    internet_service: str = Field(min_length=1)
    support_calls: int = Field(ge=0)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_version": metadata["model_version"],
        "model": metadata["model"],
        "mlflow_run_id": metadata["mlflow_run_id"],
    }


@app.get("/metrics")
def metrics():
    """Expose Prometheus metrics."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/predict")
def predict(customer: CustomerInput):
    data = customer.model_dump()

    # The API accepts the Lab 2 field name.
    # The Lab 3 model uses the normalized schema name.
    data["monthly_charges"] = data.pop("monthly_fee")

    X = pd.DataFrame([[data[name] for name in FEATURES]], columns=FEATURES)
    probability = float(model.predict_proba(X)[0, 1])
    PREDICTION_PROBABILITY.observe(probability)

    return {"churn_probability": round(probability, 3)}


