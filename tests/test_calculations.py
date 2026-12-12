import pytest

from src.fittrack_ai.calculations import TrainingInput, load_change, training_volume


def test_training_volume_is_sets_times_repetitions_times_weight():
    assert training_volume(TrainingInput(4, 8, 80)) == 2560


def test_training_volume_rejects_negative_values():
    with pytest.raises(ValueError):
        training_volume(TrainingInput(-1, 8, 80))


def test_load_change_handles_zero_baseline():
    assert load_change(10, 0) == 100
    assert load_change(0, 0) == 0
