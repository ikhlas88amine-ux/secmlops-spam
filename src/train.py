
from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Charger les donnees
df = pd.read_csv("data/raw.csv")

X = df["message"]
y = df["label"]

# Separer les donnees : 80 % train, 20 % test
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Construire le pipeline ML
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ))
])

# Entrainement
model.fit(X_train, y_train)

# Sauvegarder le modele
Path("models").mkdir(exist_ok=True)
joblib.dump(model, "models/model.joblib")

# Sauvegarder les donnees de test
test_df = pd.DataFrame({
    "message": X_test,
    "label": y_test
})

test_df.to_csv("data/test.csv", index=False)

print("Entrainement termine.")
print("Train :", len(X_train))
print("Test :", len(X_test))
print("Modele sauvegarde dans models/model.joblib")
