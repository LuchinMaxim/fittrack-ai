import logging
from fastapi.testclient import TestClient
from src.fittrack_ai.api import create_app
from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.model_service import NoteAnalyzer


def test_model_status_does_not_start_loading(tmp_path):
    analyzer = NoteAnalyzer(load_model=False)
    client = TestClient(create_app(TrainingRepository(tmp_path/'status.db'), analyzer))
    assert client.get('/model-status').json() == {
        'enabled': False, 'phase': 'disabled', 'ready': False,
        'last_error_type': None, 'model_name': analyzer.model_name,
    }


def test_inference_diagnostics_do_not_log_note(caplog):
    analyzer = NoteAnalyzer(classifier=lambda _: [{'label':'POSITIVE','score':0.9}])
    with caplog.at_level(logging.WARNING):
        analyzer.analyze('private note contents')
    assert 'ML_INFERENCE_START' in caplog.text
    assert 'ML_INFERENCE_DONE' in caplog.text
    assert 'private note contents' not in caplog.text
    assert analyzer.status()['ready'] is True
