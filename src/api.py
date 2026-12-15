
from pathlib import Path

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="SMS Spam Detection API",
    version="1.0.0"
)

# Charger le modele entraine
MODEL_PATH = Path("models/model.joblib")
model = joblib.load(MODEL_PATH)


# Validation des donnees entrantes
class SMSRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


# Route principale
@app.get("/")
def home():
    return {"message": "SMS Spam Detection API"}


# Verification de l'etat du service
@app.get("/health")
def health():
    return {"status": "healthy"}


# Prediction
@app.post("/predict")
def predict(request: SMSRequest):
    prediction = model.predict([request.message])[0]

    return {
        "prediction": str(prediction)
    }
