# FitTrack AI

Учебная информационная система учета тренировочных записей и анализа тональности русскоязычных заметок.

- Web: https://fittrack-ai-6c7ekxfbwetyiarrkanclg.streamlit.app/
- API: https://fittrack-ai-api.onrender.com/docs
- Colab: https://colab.research.google.com/github/LuchinMaxim/fittrack-ai/blob/main/notebooks/model_demo.ipynb
- Приёмка: [docs/submission_checklist.md](docs/submission_checklist.md)

## Запуск

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
# Другой терминал
python -m uvicorn src.fittrack_ai.api:app --reload
python -m pytest -q
```

## Возможности

Одна запись означает упражнение с одинаковым рабочим весом. Доступны объем, оценка 1ПМ, недельная динамика, самочувствие, фильтры, демоданные, удаление, экспорт и восстановление CSV. Нейросеть определяет тональность заметки, а числовая аналитика использует обычные формулы.

## Модель

Готовая cointegrated/rubert-tiny-sentiment-balanced, три класса: negative, neutral, positive. Собственного обучения нет. Реальное локальное выполнение шести примеров сохранено в docs/model_examples_results.csv и ноутбуке. Это маленькая авторская выборка, не независимая оценка точности. source=huggingface означает ML-вывод. source=fallback, model_name=keyword-heuristic, score=null означают резервные правила.

Переменные: FITTRACK_MODEL=cointegrated/rubert-tiny-sentiment-balanced, FITTRACK_LOAD_MODEL=true. Успешный health check не доказывает загрузку весов. Облачный ML подтверждён 14.12.2026: три POST /analyze-note вернули source=huggingface, а /model-status — ready=true. Реальные ответы и задержки: [docs/cloud_verification.json](docs/cloud_verification.json). Первый запуск с загрузкой занимал около 41 секунды; повторные запросы при проверке — менее секунды.

## Структура

app.py — Streamlit; src/fittrack_ai — API, модели, хранение и аналитика; tests — pytest и AppTest; notebooks — Colab; docs — описание и результаты; deliverables — DOCX/PPTX; tools — генераторы материалов.

## CI и deploy

GitHub Actions выполняет flake8 и pytest при push и pull request в main. В render.yaml задан autoDeployTrigger: checksPass по документации https://render.com/docs/blueprint-spec. Для существующего сервиса подтвердите применение Blueprint в Render. Unit-тесты не скачивают веса; отдельный шаг Verify real pretrained CPU inference скачивает готовую модель и требует source=huggingface. Тот же tools/render_build.sh устанавливает PyTorch 2.6.0+cpu для Render и GitHub Actions.

## Ограничения

Web и API используют отдельные SQLite-базы. Сессии браузера временные и не являются аккаунтами. Сохраняйте CSV перед закрытием. В публичный демонстрационный API не вносите личные сведения. Постоянная БД, авторизация и единое хранилище относятся к следующему этапу. Тональность не является медицинским выводом или назначением нагрузки.
