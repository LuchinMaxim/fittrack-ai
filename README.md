# FitTrack AI

## Обновлённая версия

Web: https://fittrack-ai-6c7ekxfbwetyiarrkanclg.streamlit.app/

API: https://fittrack-ai-api.onrender.com/docs

Инструкция и результаты проверки: [docs/review_and_testing.md](docs/review_and_testing.md).

Дневник поддерживает демоданные, фильтры, CSV-экспорт и восстановление, удаление, недельные графики, самочувствие, прогресс по упражнениям и оценку 1ПМ. Одна запись — одно упражнение с одинаковым весом. Web-сессии имеют отдельные временные SQLite-базы. Сохраняйте CSV перед закрытием сессии.

В новой версии используется компактная готовая модель `cointegrated/rubert-tiny-sentiment-balanced`, локально проверенная реальным инференсом. Для Render задайте `FITTRACK_MODEL=cointegrated/rubert-tiny-sentiment-balanced` и `FITTRACK_LOAD_MODEL=true`. Старые инструкции ниже о выключенной большой модели относятся к предыдущему прототипу. Если веса недоступны, API явно возвращает `source=fallback`, `model_name=keyword-heuristic`, `score=null`.

Тестирование: `python -m pytest -q`. Тесты интерфейса выполняются через Streamlit AppTest и не скачивают веса модели. Отдельный ML-запуск: `python -m examples.model_demo`.

FitTrack AI is a small training log and analysis service. It stores workout records, calculates training volume, shows progress over time, and analyses a user's post-workout note with a pre-trained Russian text classifier.

The project is intentionally split into a Streamlit web interface and a FastAPI service. Both use the same application layer, so the API can be tested and deployed independently of the interface.

## Project status

This repository contains the first working version of the course project:

- SQLite storage for workouts;
- training-volume calculations;
- note analysis through a lazily loaded Hugging Face pipeline;
- Streamlit UI;
- FastAPI endpoints;
- pytest tests and a GitHub Actions workflow.

The model is loaded on the first note-analysis request. Set `FITTRACK_MODEL` to replace the default model. If `transformers` or model weights are unavailable, the application returns a clearly marked rule-based fallback so that the rest of the system remains usable during development.

For the free Render instance, `FITTRACK_LOAD_MODEL=false` is configured to avoid exceeding the container memory limit. The Hugging Face model remains available for local runs and larger cloud instances by setting this variable to `true`.

## Local launch

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# API
uvicorn src.fittrack_ai.api:app --reload

# Web interface, in a second terminal
streamlit run app.py

# Optional: add three records for a presentation demo
python examples/seed_demo_data.py
```

API documentation is available at `http://127.0.0.1:8000/docs`.

## Tests

```powershell
pytest -q
```

If the current machine does not have the dependencies installed, run `pip install -r requirements.txt` first. The CI workflow performs this installation automatically.

## Docker

```powershell
docker build -t fittrack-ai .
docker run --rm -p 8000:8000 fittrack-ai
```

## Render API

The repository includes `render.yaml`. In Render, choose **New > Blueprint**, connect `LuchinMaxim/fittrack-ai`, select the `main` branch, and apply the blueprint. Render will create `fittrack-ai-api` and provide a URL ending in `onrender.com`. The API documentation will be at `/docs` and the health check at `/health`.

## Structure

```text
fittrack-ai/
├── app.py
├── src/fittrack_ai/
│   ├── api.py
│   ├── calculations.py
│   ├── database.py
│   ├── model_service.py
│   └── schemas.py
├── tests/
├── .github/workflows/tests.yml
├── requirements.txt
└── Procfile
```

The next iteration can add user accounts, separate exercise entities, weekly overload alerts, export to CSV, and PostgreSQL deployment. The current model analyses text and does not provide a medical diagnosis.
