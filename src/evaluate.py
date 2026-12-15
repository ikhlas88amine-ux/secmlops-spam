
import json
from pathlib import Path

import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# Charger le modele et les donnees de test
model = joblib.load("models/model.joblib")
df = pd.read_csv("data/test.csv")

# Prediction
y_true = df["label"]
y_pred = model.predict(df["message"])

# Calcul des metriques
metrics = {
    "accuracy": float(accuracy_score(y_true, y_pred)),
    "precision": float(precision_score(
        y_true, y_pred, pos_label="spam", zero_division=0
    )),
    "recall": float(recall_score(
        y_true, y_pred, pos_label="spam", zero_division=0
    )),
    "f1": float(f1_score(
        y_true, y_pred, pos_label="spam", zero_division=0
    ))
}

# Sauvegarder les resultats
Path("reports").mkdir(exist_ok=True)

with open("reports/metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=4)

print(json.dumps(metrics, indent=4))
