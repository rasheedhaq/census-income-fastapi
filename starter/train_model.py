# Script to train machine learning model.

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from starter.ml.data import CAT_FEATURES, LABEL, load_data, process_data
from starter.ml.model import (
    compute_model_metrics,
    compute_slice_metrics,
    inference,
    save_artifacts,
    train_model,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "census.csv"
MODEL_DIR = ROOT / "model"
SLICE_OUTPUT_PATH = ROOT / "slice_output.txt"
SLICE_FEATURES = ["education", "race", "sex"]
TEST_SIZE = 0.20
RANDOM_STATE = 42


def split_data(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the deterministic stratified (train, held-out) split."""
    return train_test_split(
        data,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=data[LABEL],
    )


def write_slice_output(
    model, test: pd.DataFrame, encoder, lb, path: Path = SLICE_OUTPUT_PATH
) -> list[dict]:
    """Evaluate every value of each feature in SLICE_FEATURES on held-out
    data and write labeled metrics to `path`."""
    lines = [
        "# Slice metrics on the held-out evaluation split "
        f"(test_size={TEST_SIZE}, random_state={RANDOM_STATE}, "
        f"{len(test)} rows)",
        "# pos = actual >50K rows, pred_pos = predicted >50K rows.",
        "# Metrics use zero_division=1: with pred_pos=0 precision is "
        "reported as 1.0;",
        "# with pos=0 recall is reported as 1.0. Treat small slices as "
        "unreliable.",
    ]
    all_results = []
    for feature in SLICE_FEATURES:
        results = compute_slice_metrics(
            model, test, feature, CAT_FEATURES, LABEL, encoder, lb
        )
        all_results.extend(results)
        lines.append("")
        lines.append(f"## feature: {feature}")
        for r in results:
            lines.append(
                f"feature={r['feature']} | value={r['value']} | "
                f"n={r['n']} | pos={r['positives']} | "
                f"pred_pos={r['predicted_positives']} | "
                f"precision={r['precision']:.4f} | "
                f"recall={r['recall']:.4f} | f1={r['f1']:.4f}"
            )
    Path(path).write_text("\n".join(lines) + "\n")
    return all_results


def main() -> None:
    data = load_data(DATA_PATH)
    train, test = split_data(data)

    X_train, y_train, encoder, lb = process_data(
        train, categorical_features=CAT_FEATURES, label=LABEL, training=True
    )
    # Held-out data is transformed with the encoders fitted on train only.
    X_test, y_test, _, _ = process_data(
        test,
        categorical_features=CAT_FEATURES,
        label=LABEL,
        training=False,
        encoder=encoder,
        lb=lb,
    )

    model = train_model(X_train, y_train)
    preds = inference(model, X_test)
    precision, recall, fbeta = compute_model_metrics(y_test, preds)

    print(f"Train rows: {len(train)}, held-out rows: {len(test)}")
    print(
        f"Held-out precision: {precision:.4f} | "
        f"recall: {recall:.4f} | F1: {fbeta:.4f}"
    )

    save_artifacts(model, encoder, lb, MODEL_DIR)
    print(f"Saved model and preprocessing artifacts to {MODEL_DIR.name}/")

    write_slice_output(model, test, encoder, lb)
    print(f"Wrote slice metrics to {SLICE_OUTPUT_PATH.name}")


if __name__ == "__main__":
    main()
