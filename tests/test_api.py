"""API tests exercising the real saved model and fitted preprocessing."""

from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from main import EXAMPLE, FEATURE_COLUMNS, app
from starter.ml.data import CAT_FEATURES, process_data
from starter.ml.model import inference, load_artifacts

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"

HIGH_INCOME = dict(EXAMPLE)

LOW_INCOME = {
    "age": 23,
    "workclass": "Private",
    "fnlgt": 287927,
    "education": "11th",
    "education-num": 7,
    "marital-status": "Never-married",
    "occupation": "Handlers-cleaners",
    "relationship": "Own-child",
    "race": "White",
    "sex": "Male",
    "capital-gain": 0,
    "capital-loss": 0,
    "hours-per-week": 20,
    "native-country": "United-States",
}


@pytest.fixture(scope="module")
def client() -> TestClient:
    """Return a TestClient bound to the real application."""
    return TestClient(app)


def direct_prediction(record: dict) -> str:
    """Predict straight from the saved artifacts, bypassing the API."""
    model, encoder, lb = load_artifacts(MODEL_DIR)
    X, _, _, _ = process_data(
        pd.DataFrame([record])[FEATURE_COLUMNS],
        categorical_features=CAT_FEATURES,
        training=False,
        encoder=encoder,
        lb=lb,
    )
    return str(lb.inverse_transform(inference(model, X))[0])


def test_get_root(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to the Census income prediction API."
    }


def test_post_predicts_high_income(client: TestClient) -> None:
    response = client.post("/predict", json=HIGH_INCOME)
    assert response.status_code == 200
    assert response.json() == {"prediction": ">50K"}
    assert direct_prediction(HIGH_INCOME) == ">50K"


def test_post_predicts_low_income(client: TestClient) -> None:
    response = client.post("/predict", json=LOW_INCOME)
    assert response.status_code == 200
    assert response.json() == {"prediction": "<=50K"}
    assert direct_prediction(LOW_INCOME) == "<=50K"


def test_post_rejects_missing_hyphenated_field(client: TestClient) -> None:
    payload = {k: v for k, v in LOW_INCOME.items() if k != "marital-status"}
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "marital-status" in response.text
