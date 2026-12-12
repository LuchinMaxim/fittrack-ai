import pytest
from datetime import date

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from src.fittrack_ai import api
from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.model_service import NoteAnalyzer


def test_health_endpoint():
    client = TestClient(api.app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_training_and_statistics_endpoints(tmp_path):
    repository = TrainingRepository(tmp_path / "api.db")
    client = TestClient(api.create_app(repository, NoteAnalyzer(classifier=lambda _: [{"label": "POSITIVE", "score": 0.9}])))
    response = client.post("/trainings", json={
        "date": date(2026, 12, 11).isoformat(), "exercise": "Squat",
        "sets": 3, "repetitions": 5, "weight_kg": 60, "mood": 4,
    })
    assert response.status_code == 201
    assert response.json()["volume_kg"] == 900
    assert client.get("/statistics").json()["training_count"] == 1


def test_note_endpoint_uses_injected_analyzer(tmp_path):
    repository = TrainingRepository(tmp_path / "api.db")
    analyzer = NoteAnalyzer(classifier=lambda _: [{"label": "POSITIVE", "score": 0.9}])
    client = TestClient(api.create_app(repository, analyzer))
    response = client.post("/analyze-note", json={"text": "Отличная тренировка"})
    assert response.status_code == 200
    assert response.json()["label"] == "POSITIVE"
