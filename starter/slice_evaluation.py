"""Evaluate saved artifacts on the held-out split without retraining.

Run from the project root: ``python -m starter.slice_evaluation``.
"""

from starter.ml.data import CAT_FEATURES, LABEL, load_data, process_data
from starter.ml.model import compute_model_metrics, inference, load_artifacts
from starter.train_model import (
    DATA_PATH,
    MODEL_DIR,
    SLICE_OUTPUT_PATH,
    split_data,
    write_slice_output,
)


def main() -> None:
    model, encoder, lb = load_artifacts(MODEL_DIR)
    _, test = split_data(load_data(DATA_PATH))
    X_test, y_test, _, _ = process_data(
        test,
        categorical_features=CAT_FEATURES,
        label=LABEL,
        training=False,
        encoder=encoder,
        lb=lb,
    )
    precision, recall, fbeta = compute_model_metrics(
        y_test, inference(model, X_test)
    )
    print(f"Held-out rows: {len(test)}")
    print(
        f"Held-out precision: {precision:.4f} | "
        f"recall: {recall:.4f} | F1: {fbeta:.4f}"
    )
    write_slice_output(model, test, encoder, lb)
    print(f"Wrote slice metrics to {SLICE_OUTPUT_PATH.name}")


if __name__ == "__main__":
    main()
