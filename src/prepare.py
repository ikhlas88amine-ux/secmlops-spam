"""Prepare the SMS Spam Collection for the DVC-managed ML pipeline."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "data" / "SMSSpamCollection"
OUTPUT_PATH = ROOT / "artifacts" / "raw.csv"


def main() -> None:
    if not SOURCE_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {SOURCE_PATH}")

    df = pd.read_csv(
        SOURCE_PATH,
        sep="\t",
        names=["label", "message"],
        encoding="utf-8",
    )
    df = df.dropna(subset=["label", "message"]).drop_duplicates()
    df = df[df["label"].isin(["ham", "spam"])].copy()

    if df.empty or set(df["label"].unique()) != {"ham", "spam"}:
        raise ValueError("The dataset must contain both ham and spam classes")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Prepared {len(df)} SMS messages")
    print(df["label"].value_counts().to_string())


if __name__ == "__main__":
    main()
