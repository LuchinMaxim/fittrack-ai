from datetime import date
import pytest
from pydantic import ValidationError
from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.schemas import TrainingCreate, Training, NoteRequest
from src.fittrack_ai.analytics import training_advice, estimated_one_rep_max


def test_statistics_include_more_than_100_records(tmp_path):
    repo = TrainingRepository(tmp_path / 'many.db')
    item = TrainingCreate(date=date(2026, 12, 1), exercise='Squat', sets=3, repetitions=8, weight_kg=60)
    for _ in range(105):
        repo.add(item)
    assert repo.statistics()['training_count'] == 105
    assert repo.statistics()['total_volume_kg'] == 151200


@pytest.mark.parametrize('value', ['   ', '\t'])
def test_notes_reject_whitespace(value):
    with pytest.raises(ValidationError):
        NoteRequest(text=value)


def test_nonfinite_weights_rejected():
    with pytest.raises(ValidationError):
        TrainingCreate(date=date.today(), exercise='Squat', sets=3, repetitions=8, weight_kg=float('nan'))


def test_comparing_different_exercises_does_not_warn_about_growth():
    first = Training(id=1, date=date(2026, 12, 1), exercise='Bench', sets=3, repetitions=8, weight_kg=20, volume_kg=480)
    second = Training(id=2, date=date(2026, 12, 2), exercise='Squat', sets=3, repetitions=8, weight_kg=60, volume_kg=1440)
    assert not any('30%' in message for message in training_advice([first, second]))
    assert estimated_one_rep_max(60, 1) == 60
