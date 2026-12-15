
from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_predict_spam():
    response = client.post(
        "/predict",
        json={"message": "Congratulations! You won a free prize!"}
    )
    assert response.status_code == 200
    assert response.json()["prediction"] == "spam"


def test_predict_ham():
    response = client.post(
        "/predict",
        json={"message": "Hello, see you tomorrow at university."}
    )
    assert response.status_code == 200
    assert response.json()["prediction"] == "ham"


def test_empty_message():
    response = client.post(
        "/predict",
        json={"message": ""}
    )
    assert response.status_code == 422


def test_long_message():
    response = client.post(
        "/predict",
        json={"message": "a" * 2001}
    )
    assert response.status_code == 422


def test_missing_message():
    response = client.post("/predict", json={})
    assert response.status_code == 422
