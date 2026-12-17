"""Train the SMS classifier and save DVC-managed model/test artifacts."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "artifacts" / "raw.csv"
MODEL_PATH = ROOT / "artifacts" / "model.joblib"
TEST_PATH = ROOT / "artifacts" / "test.csv"


def main() -> None:
    if not INPUT_PATH.is_file():
        raise FileNotFoundError(
            f"{INPUT_PATH} is missing. Run `dvc repro` or `python src/prepare.py` first."
        )

    df = pd.read_csv(INPUT_PATH).dropna(subset=["message", "label"])
    if df.empty or set(df["label"].unique()) != {"ham", "spam"}:
        raise ValueError("Training data must contain both ham and spam classes")

    X_train, X_test, y_train, y_test = train_test_split(
        df["message"].astype(str),
        df["label"].astype(str),
        test_size=0.2,
        random_state=42,
        stratify=df["label"],
    )

    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )
    model.fit(X_train, y_train)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    pd.DataFrame({"message": X_test, "label": y_test}).to_csv(
        TEST_PATH, index=False
    )

    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    print(f"Model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    main()
