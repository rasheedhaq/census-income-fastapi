from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import fbeta_score, precision_score, recall_score
from sklearn.preprocessing import LabelBinarizer, OneHotEncoder

from starter.ml.data import process_data

MODEL_FILENAME = "model.pkl"
ENCODER_FILENAME = "encoder.pkl"
LB_FILENAME = "lb.pkl"


def train_model(
    X_train: np.ndarray, y_train: np.ndarray
) -> RandomForestClassifier:
    """
    Trains a machine learning model and returns it.

    Inputs
    ------
    X_train : np.ndarray
        Training data.
    y_train : np.ndarray
        Labels.
    Returns
    -------
    model : RandomForestClassifier
        Trained machine learning model.
    """
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    return model


def compute_model_metrics(
    y: np.ndarray, preds: np.ndarray
) -> tuple[float, float, float]:
    """
    Validates the trained machine learning model using precision, recall,
    and F1.

    Inputs
    ------
    y : np.ndarray
        Known labels, binarized.
    preds : np.ndarray
        Predicted labels, binarized.
    Returns
    -------
    precision : float
    recall : float
    fbeta : float
    """
    fbeta = fbeta_score(y, preds, beta=1, zero_division=1)
    precision = precision_score(y, preds, zero_division=1)
    recall = recall_score(y, preds, zero_division=1)
    return float(precision), float(recall), float(fbeta)


def inference(model: RandomForestClassifier, X: np.ndarray) -> np.ndarray:
    """ Run model inferences and return the predictions.

    Inputs
    ------
    model : RandomForestClassifier
        Trained machine learning model.
    X : np.ndarray
        Data used for prediction.
    Returns
    -------
    preds : np.ndarray
        Predictions from the model.
    """
    return model.predict(X)


def compute_slice_metrics(
    model: RandomForestClassifier,
    data: pd.DataFrame,
    feature: str,
    categorical_features: list[str],
    label: str,
    encoder: OneHotEncoder,
    lb: LabelBinarizer,
) -> list[dict]:
    """Compute precision, recall and F1 for each distinct value of `feature`.

    `data` must be labeled evaluation data; it is transformed with the
    already-fitted `encoder` and `lb` (no refitting).

    Returns
    -------
    list of dict
        One entry per value, sorted by value, with keys ``feature``,
        ``value``, ``n``, ``positives`` (actual), ``predicted_positives``,
        ``precision``, ``recall`` and ``f1``.
    """
    results = []
    for value in sorted(data[feature].unique()):
        subset = data[data[feature] == value]
        X_slice, y_slice, _, _ = process_data(
            subset,
            categorical_features=categorical_features,
            label=label,
            training=False,
            encoder=encoder,
            lb=lb,
        )
        preds = inference(model, X_slice)
        precision, recall, fbeta = compute_model_metrics(y_slice, preds)
        results.append(
            {
                "feature": feature,
                "value": value,
                "n": len(subset),
                "positives": int(y_slice.sum()),
                "predicted_positives": int(preds.sum()),
                "precision": precision,
                "recall": recall,
                "f1": fbeta,
            }
        )
    return results


def save_artifacts(
    model: RandomForestClassifier,
    encoder: OneHotEncoder,
    lb: LabelBinarizer,
    model_dir: str | Path,
) -> None:
    """Save the model and fitted preprocessing objects under `model_dir`."""
    model_dir = Path(model_dir)
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_dir / MODEL_FILENAME)
    joblib.dump(encoder, model_dir / ENCODER_FILENAME)
    joblib.dump(lb, model_dir / LB_FILENAME)


def load_artifacts(
    model_dir: str | Path,
) -> tuple[RandomForestClassifier, OneHotEncoder, LabelBinarizer]:
    """Load the model, fitted OneHotEncoder and fitted LabelBinarizer."""
    model_dir = Path(model_dir)
    model = joblib.load(model_dir / MODEL_FILENAME)
    encoder = joblib.load(model_dir / ENCODER_FILENAME)
    lb = joblib.load(model_dir / LB_FILENAME)
    return model, encoder, lb
