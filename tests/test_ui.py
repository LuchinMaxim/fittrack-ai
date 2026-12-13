"""Real Streamlit script runs without starting network services or downloading models."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = Path(__file__).parents[1] / 'app.py'


def test_new_visitor_can_load_examples_and_filter_history(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(str(APP)).run(timeout=20)
    assert not app.exception
    assert any('Как пользоваться' in expander.label for expander in app.expander)
    app.sidebar.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value == '3'
    assert len(app.dataframe) == 2
    app.selectbox[0].select('Приседания').run()
    assert not app.exception
    assert len(app.dataframe[0].value) == 1


def test_save_validation_and_volume(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(str(APP)).run(timeout=20)
    next(b for b in app.button if b.label == 'Сохранить').click().run()
    assert app.error
    assert app.metric[0].value == '0'
    app.text_input[0].set_value('Приседания')
    app.number_input[1].set_value(8)
    app.number_input[2].set_value(60.0)
    next(b for b in app.button if b.label == 'Сохранить').click().run()
    assert not app.exception
    assert app.metric[0].value == '1'
    assert app.metric[1].value == '1440 кг'
    app.checkbox[0].check().run()
    next(b for b in app.button if b.label == 'Удалить запись').click().run()
    assert not app.exception
    assert app.metric[0].value == '0'


def test_visitor_sessions_do_not_share_records(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = AppTest.from_file(str(APP)).run(timeout=20)
    first.sidebar.button[0].click().run()
    second = AppTest.from_file(str(APP)).run(timeout=20)
    assert second.metric[0].value == '0'
