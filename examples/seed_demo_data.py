"""Populate a local database with a few records for a presentation demo."""

from datetime import date, timedelta
from pathlib import Path

from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.schemas import TrainingCreate


def seed(path: str | Path = "fittrack.db") -> None:
    repository = TrainingRepository(path)
    records = [
        ("Приседания", 3, 8, 60, 4, "Хорошая тренировка, удалось сохранить технику."),
        ("Жим лежа", 4, 8, 50, 4, "Нагрузка ощущалась умеренной."),
        ("Тяга верхнего блока", 3, 10, 45, 3, "Было тяжеловато, чувствую усталость."),
    ]
    for offset, (exercise, sets, repetitions, weight, mood, note) in enumerate(records):
        repository.add(TrainingCreate(
            date=date.today() - timedelta(days=(2 - offset) * 3),
            exercise=exercise, sets=sets, repetitions=repetitions,
            weight_kg=weight, duration_min=45, mood=mood, note=note,
        ))


if __name__ == "__main__":
    seed()
    print("Demo data added to fittrack.db")
