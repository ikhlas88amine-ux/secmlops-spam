"""Evaluate the model and fail the DVC stage when the ML quality gate fails."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "artifacts" / "model.joblib"
TEST_PATH = ROOT / "artifacts" / "test.csv"
METRICS_PATH = ROOT / "artifacts" / "metrics.json"


def evaluate(min_f1: float) -> dict:
    if not 0.0 <= min_f1 <= 1.0:
        raise ValueError("The minimum F1 threshold must be between 0 and 1")
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    if not TEST_PATH.is_file():
        raise FileNotFoundError(f"Test dataset not found: {TEST_PATH}")

    model = joblib.load(MODEL_PATH)
    test_df = pd.read_csv(TEST_PATH)
    if not {"message", "label"}.issubset(test_df.columns) or test_df.empty:
        raise ValueError("Test CSV must be non-empty and contain message,label")

    y_true = test_df["label"].astype(str)
    y_pred = model.predict(test_df["message"].fillna("").astype(str))
    spam_f1 = float(
        f1_score(y_true, y_pred, pos_label="spam", zero_division=0)
    )
    passed = spam_f1 >= min_f1

    metrics = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision_spam": float(
            precision_score(y_true, y_pred, pos_label="spam", zero_division=0)
        ),
        "recall_spam": float(
            recall_score(y_true, y_pred, pos_label="spam", zero_division=0)
        ),
        "f1": spam_f1,
        "minimum_f1": float(min_f1),
        "quality_gate": "PASSED" if passed else "FAILED",
        "test_samples": int(len(test_df)),
        "confusion_matrix_labels": ["ham", "spam"],
        "confusion_matrix": confusion_matrix(
            y_true, y_pred, labels=["ham", "spam"]
        ).tolist(),
    }

    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))

    if not passed:
        print(
            f"ML QUALITY GATE FAILED: spam F1 {spam_f1:.4f} "
            f"is below required {min_f1:.4f}",
            file=sys.stderr,
        )
    else:
        print(f"ML QUALITY GATE PASSED: spam F1 >= {min_f1:.2f}")
    return metrics


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-f1", type=float, required=True)
    args = parser.parse_args()
    result = evaluate(args.min_f1)
    return 0 if result["quality_gate"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
