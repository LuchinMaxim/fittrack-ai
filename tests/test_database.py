from datetime import date

from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.schemas import TrainingCreate


def test_repository_round_trip(tmp_path):
    repository = TrainingRepository(tmp_path / "test.db")
    item = repository.add(TrainingCreate(date=date(2026, 12, 11), exercise="Squat", sets=3, repetitions=5, weight_kg=60, mood=4, note="Хорошо"))
    assert item.volume_kg == 900
    assert repository.list()[0].exercise == "Squat"
    assert repository.statistics() == {"training_count": 1, "total_volume_kg": 900.0, "average_mood": 4.0}
