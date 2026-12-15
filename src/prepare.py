from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")

# Charger le dataset
df = pd.read_csv(
    DATA_DIR / "SMSSpamCollection",
    sep="\t",
    names=["label", "message"]
)

# Supprimer les valeurs manquantes
df = df.dropna()

# Supprimer les doublons
df = df.drop_duplicates()

# Vérifier les classes
df = df[df["label"].isin(["ham", "spam"])]

# Sauvegarder les données
df.to_csv(DATA_DIR / "raw.csv", index=False)

print("Preparation terminee.")
print("Nombre de messages :", len(df))
print(df["label"].value_counts())