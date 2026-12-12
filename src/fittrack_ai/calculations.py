"""Pure domain calculations used by both the UI and the API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class TrainingInput:
    sets: int
    repetitions: int
    weight_kg: float
    duration_min: float = 0.0


def training_volume(training: TrainingInput) -> float:
    """Return volume in kilograms for a strength exercise."""
    if training.sets < 0 or training.repetitions < 0 or training.weight_kg < 0:
        raise ValueError("sets, repetitions and weight_kg must be non-negative")
    return round(training.sets * training.repetitions * training.weight_kg, 2)


def total_volume(trainings: Iterable[TrainingInput]) -> float:
    return round(sum(training_volume(item) for item in trainings), 2)


def load_change(current: float, previous: float) -> float:
    """Return percentage change, using zero when the previous value is zero."""
    if previous == 0:
        return 0.0 if current == 0 else 100.0
    return round((current - previous) / previous * 100, 2)
