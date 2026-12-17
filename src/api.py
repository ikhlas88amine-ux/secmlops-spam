from pathlib import Path
import os

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="SMS Spam Detection API",
    version="1.0.0"
)

# Keep the existing repository model as the default for local tests/dev.
# The Docker image sets MODEL_PATH to the model produced and quality-gated by DVC.
MODEL_PATH = Path(os.getenv("MODEL_PATH", "models/model.joblib"))
model = joblib.load(MODEL_PATH)


class SMSRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.get("/")
def home():
    return {"message": "SMS Spam Detection API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/predict")
def predict(request: SMSRequest):
    prediction = model.predict([request.message])[0]
    return {"prediction": str(prediction)}
