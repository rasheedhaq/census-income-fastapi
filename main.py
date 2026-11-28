"""FastAPI app serving the trained Census income classifier."""

from pathlib import Path

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

from starter.ml.data import CAT_FEATURES, clean_data, process_data
from starter.ml.model import inference, load_artifacts

MODEL_DIR = Path(__file__).resolve().parent / "model"

# Training column order (excluding the label) expected by process_data.
FEATURE_COLUMNS = [
    "age",
    "workclass",
    "fnlgt",
    "education",
    "education-num",
    "marital-status",
    "occupation",
    "relationship",
    "race",
    "sex",
    "capital-gain",
    "capital-loss",
    "hours-per-week",
    "native-country",
]

EXAMPLE = {
    "age": 52,
    "workclass": "Self-emp-inc",
    "fnlgt": 287927,
    "education": "HS-grad",
    "education-num": 9,
    "marital-status": "Married-civ-spouse",
    "occupation": "Exec-managerial",
    "relationship": "Wife",
    "race": "White",
    "sex": "Female",
    "capital-gain": 15024,
    "capital-loss": 0,
    "hours-per-week": 40,
    "native-country": "United-States",
}

# Loaded once at import; inference never trains or refits preprocessing.
model, encoder, lb = load_artifacts(MODEL_DIR)


class CensusInput(BaseModel):
    """One Census record; hyphenated features use their original names."""

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={"examples": [EXAMPLE]},
    )

    age: int = Field(..., ge=0)
    workclass: str
    fnlgt: int = Field(..., ge=0)
    education: str
    education_num: int = Field(..., alias="education-num", ge=0)
    marital_status: str = Field(..., alias="marital-status")
    occupation: str
    relationship: str
    race: str
    sex: str
    capital_gain: int = Field(..., alias="capital-gain", ge=0)
    capital_loss: int = Field(..., alias="capital-loss", ge=0)
    hours_per_week: int = Field(..., alias="hours-per-week", ge=0)
    native_country: str = Field(..., alias="native-country")


class Prediction(BaseModel):
    """Model output: the predicted salary class label."""

    prediction: str = Field(..., examples=[">50K"])


app = FastAPI(
    title="Census Income Classifier API",
    description="Predicts whether income exceeds $50K/yr from Census data.",
    version="1.0.0",
)


@app.get("/")
def welcome() -> dict[str, str]:
    """Return a welcome message."""
    return {"message": "Welcome to the Census income prediction API."}


@app.post(
    "/predict",
    response_model=Prediction,
    summary="Predict salary class",
    description=(
        "Runs the saved RandomForest model with the fitted OneHotEncoder and "
        "LabelBinarizer on one Census record and returns '<=50K' or '>50K'."
    ),
)
def predict(record: CensusInput) -> Prediction:
    """Predict the salary class for a single Census record."""
    row = pd.DataFrame([record.model_dump(by_alias=True)])[FEATURE_COLUMNS]
    X, _, _, _ = process_data(
        clean_data(row),
        categorical_features=CAT_FEATURES,
        training=False,
        encoder=encoder,
        lb=lb,
    )
    pred = inference(model, X)
    return Prediction(prediction=str(lb.inverse_transform(pred)[0]))
