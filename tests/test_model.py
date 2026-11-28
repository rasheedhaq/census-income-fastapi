"""Unit tests for data cleaning, preprocessing and model functions."""

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

from starter.ml.data import (
    CAT_FEATURES,
    LABEL,
    clean_data,
    load_data,
    process_data,
)
from starter.ml.model import (
    compute_model_metrics,
    compute_slice_metrics,
    inference,
    load_artifacts,
    save_artifacts,
    train_model,
)
from starter.train_model import DATA_PATH, MODEL_DIR, split_data


@pytest.fixture(scope="module")
def census() -> pd.DataFrame:
    return load_data(DATA_PATH)


@pytest.fixture(scope="module")
def processed(census: pd.DataFrame):
    sample = census.sample(n=2000, random_state=0)
    train, test = sample.iloc[:1500], sample.iloc[1500:]
    X_train, y_train, encoder, lb = process_data(
        train, CAT_FEATURES, label=LABEL, training=True
    )
    X_test, y_test, _, _ = process_data(
        test, CAT_FEATURES, label=LABEL, training=False,
        encoder=encoder, lb=lb,
    )
    return X_train, y_train, X_test, y_test, encoder, lb


def test_clean_data_strips_whitespace_and_keeps_names() -> None:
    raw = pd.DataFrame(
        {" marital-status": [" Never-married ", "Married-civ-spouse"],
         " age": [39, 50],
         "salary ": [" <=50K", ">50K "]}
    )
    cleaned = clean_data(raw)
    assert list(cleaned.columns) == ["marital-status", "age", "salary"]
    assert cleaned["marital-status"].tolist() == [
        "Never-married", "Married-civ-spouse"
    ]
    assert cleaned["salary"].tolist() == ["<=50K", ">50K"]
    assert cleaned["age"].tolist() == [39, 50]


def test_load_data_has_no_padded_values(census: pd.DataFrame) -> None:
    assert "education-num" in census.columns
    assert set(census[LABEL].unique()) == {"<=50K", ">50K"}
    for column in CAT_FEATURES:
        values = census[column]
        assert (values == values.str.strip()).all()


def test_process_data_reuses_fitted_encoder(processed) -> None:
    X_train, y_train, X_test, y_test, encoder, lb = processed
    assert X_train.shape[1] == X_test.shape[1]
    assert set(np.unique(y_train)) <= {0, 1}
    assert list(lb.classes_) == ["<=50K", ">50K"]

    unseen = pd.DataFrame([{
        "age": 30, "workclass": "Unknown-work", "fnlgt": 1, "education":
        "Bachelors", "education-num": 13, "marital-status": "Never-married",
        "occupation": "Sales", "relationship": "Unmarried", "race": "White",
        "sex": "Male", "capital-gain": 0, "capital-loss": 0,
        "hours-per-week": 40, "native-country": "United-States",
    }])
    X_unseen, y_unseen, enc_out, lb_out = process_data(
        unseen, CAT_FEATURES, training=False, encoder=encoder, lb=lb
    )
    assert enc_out is encoder and lb_out is lb
    assert X_unseen.shape == (1, X_train.shape[1])
    assert y_unseen.size == 0


def test_train_model_returns_fitted_classifier(processed) -> None:
    X_train, y_train, X_test, y_test, _, _ = processed
    model = train_model(X_train, y_train)
    assert isinstance(model, RandomForestClassifier)
    assert model.n_features_in_ == X_train.shape[1]
    # Must beat the majority-class baseline on unseen rows.
    baseline = max(y_test.mean(), 1 - y_test.mean())
    accuracy = (inference(model, X_test) == y_test).mean()
    assert accuracy > baseline


def test_inference_returns_binary_prediction_per_row(processed) -> None:
    X_train, y_train, X_test, _, _, _ = processed
    model = train_model(X_train, y_train)
    preds = inference(model, X_test)
    assert preds.shape == (X_test.shape[0],)
    assert set(np.unique(preds)) <= {0, 1}


def test_compute_model_metrics_known_values() -> None:
    y = np.array([1, 0, 1, 1, 0])
    preds = np.array([1, 0, 0, 1, 1])
    precision, recall, f1 = compute_model_metrics(y, preds)
    assert precision == pytest.approx(2 / 3)
    assert recall == pytest.approx(2 / 3)
    assert f1 == pytest.approx(2 / 3)

    precision, recall, f1 = compute_model_metrics(
        np.array([1, 1]), np.array([1, 1])
    )
    assert (precision, recall, f1) == (1.0, 1.0, 1.0)


def test_save_and_load_artifacts_round_trip(processed, tmp_path) -> None:
    X_train, y_train, X_test, _, encoder, lb = processed
    model = train_model(X_train, y_train)
    save_artifacts(model, encoder, lb, tmp_path)
    loaded_model, loaded_encoder, loaded_lb = load_artifacts(tmp_path)
    np.testing.assert_array_equal(
        inference(loaded_model, X_test), inference(model, X_test)
    )
    assert list(loaded_lb.classes_) == list(lb.classes_)
    assert len(loaded_encoder.categories_) == len(CAT_FEATURES)


def test_compute_slice_metrics_covers_every_value(census) -> None:
    model, encoder, lb = load_artifacts(MODEL_DIR)
    _, test = split_data(census)
    results = compute_slice_metrics(
        model, test, "sex", CAT_FEATURES, LABEL, encoder, lb
    )
    assert [r["value"] for r in results] == sorted(test["sex"].unique())
    assert sum(r["n"] for r in results) == len(test)
    for r in results:
        assert r["feature"] == "sex"
        for key in ("precision", "recall", "f1"):
            assert 0.0 <= r[key] <= 1.0


def test_saved_artifacts_reproduce_held_out_metrics(census) -> None:
    model, encoder, lb = load_artifacts(MODEL_DIR)
    _, test = split_data(census)
    X_test, y_test, _, _ = process_data(
        test, CAT_FEATURES, label=LABEL, training=False,
        encoder=encoder, lb=lb,
    )
    precision, recall, f1 = compute_model_metrics(
        y_test, inference(model, X_test)
    )
    assert precision == pytest.approx(0.8009, abs=5e-4)
    assert recall == pytest.approx(0.5874, abs=5e-4)
    assert f1 == pytest.approx(0.6777, abs=5e-4)
