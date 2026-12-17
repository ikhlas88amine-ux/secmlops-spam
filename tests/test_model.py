import joblib
import pytest

MESSAGES = [
    "WINNER!! Claim your free cash prize now, text WIN to 80086",
    "Are we still meeting for lunch today?",
]


@pytest.fixture(scope="module")
def model():
    return joblib.load("models/model.joblib")


def test_classes(model):
    assert sorted(model.classes_) == ["ham", "spam"]


def test_predictions_format(model):
    predictions = model.predict(MESSAGES)
    assert len(predictions) == len(MESSAGES)
    assert set(predictions) <= {"ham", "spam"}


def test_probabilities(model):
    probabilities = model.predict_proba(MESSAGES)
    assert ((probabilities >= 0) & (probabilities <= 1)).all()
    assert probabilities.sum(axis=1) == pytest.approx([1.0, 1.0])
