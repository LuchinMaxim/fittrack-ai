from datetime import date

from src.fittrack_ai.analytics import estimated_one_rep_max, exercise_summary, weekly_volume
from src.fittrack_ai.schemas import Training


def make_training(identifier, workout_date, exercise, volume, weight=60, repetitions=8):
    return Training(id=identifier, date=workout_date, exercise=exercise, sets=3, repetitions=repetitions, weight_kg=weight, duration_min=45, mood=4, note="", volume_kg=volume)


def test_estimated_one_rep_max_uses_epley_formula():
    assert estimated_one_rep_max(60, 8) == 76.0


def test_weekly_volume_groups_records_by_monday():
    items = [make_training(1, date(2026, 12, 7), "Squat", 1440), make_training(2, date(2026, 12, 10), "Bench", 1000)]
    assert weekly_volume(items) == [{"week": "2026-12-07", "volume_kg": 2440.0}]


def test_exercise_summary_contains_latest_estimated_one_rep_max():
    summary = exercise_summary([make_training(1, date(2026, 12, 7), "Squat", 1440)])
    assert summary[0]["estimated_1rm_kg"] == 76.0
