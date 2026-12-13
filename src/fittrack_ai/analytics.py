"""User-facing training analytics built from stored workout records."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from typing import Iterable

from .schemas import Training


def estimated_one_rep_max(weight_kg: float, repetitions: int) -> float:
    """Estimate one-repetition maximum using the Epley formula."""
    if weight_kg < 0 or repetitions < 0:
        raise ValueError("weight and repetitions must be non-negative")
    if repetitions == 0 or weight_kg == 0:
        return 0.0
    return round(weight_kg if repetitions == 1 else weight_kg * (1 + repetitions / 30), 2)


def weekly_volume(trainings: Iterable[Training]) -> list[dict[str, float | str]]:
    grouped: defaultdict[str, float] = defaultdict(float)
    for item in trainings:
        monday = item.date - timedelta(days=item.date.weekday())
        grouped[monday.isoformat()] += item.volume_kg
    return [
        {"week": week, "volume_kg": round(volume, 2)}
        for week, volume in sorted(grouped.items())
    ]


def exercise_summary(trainings: Iterable[Training]) -> list[dict[str, float | int | str]]:
    grouped: defaultdict[str, list[Training]] = defaultdict(list)
    for item in trainings:
        grouped[item.exercise].append(item)
    result = []
    for exercise, records in grouped.items():
        latest = max(records, key=lambda item: (item.date, item.id))
        result.append({
            "exercise": exercise,
            "sessions": len(records),
            "best_volume_kg": round(max(item.volume_kg for item in records), 2),
            "latest_volume_kg": round(latest.volume_kg, 2),
            "estimated_1rm_kg": estimated_one_rep_max(latest.weight_kg, latest.repetitions),
        })
    return sorted(result, key=lambda item: str(item["exercise"]))


def training_advice(trainings: Iterable[Training]) -> list[str]:
    records = sorted(trainings, key=lambda item: (item.date, item.id))
    if not records:
        return ["Добавьте первую тренировку, чтобы получить рекомендации."]
    advice: list[str] = []
    last = records[-1]
    if last.mood <= 2:
        advice.append("Последнее самочувствие низкое. Снизьте интенсивность и добавьте подробную заметку.")
    comparable = [item for item in records[:-1] if item.exercise == last.exercise and item.date < last.date]
    if comparable:
        previous = comparable[-1]
        if previous.volume_kg > 0 and last.volume_kg >= previous.volume_kg * 1.3:
            advice.append(f"Объём упражнения «{last.exercise}» вырос более чем на 30% относительно предыдущей записи этого упражнения. Проверьте введённые значения и самочувствие.")
    if last.note.strip():
        advice.append("Используйте заметки после каждой тренировки, чтобы сравнивать нагрузку с самочувствием.")
    else:
        advice.append("Добавьте заметку после следующей тренировки для анализа текстового самочувствия.")
    return advice
