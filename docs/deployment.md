# Развертывание

## Текущая рабочая конфигурация

Модель cointegrated/rubert-tiny-sentiment-balanced работает на CPU. Переменные Render: FITTRACK_MODEL=cointegrated/rubert-tiny-sentiment-balanced, FITTRACK_LOAD_MODEL=true. Build Command: bash tools/render_build.sh. Скрипт устанавливает PyTorch 2.6.0+cpu из официального индекса, затем общие зависимости и проверяет отсутствие CUDA в сборке.

Start Command: uvicorn src.fittrack_ai.api:app --host 0.0.0.0 --port $PORT.

В render.yaml указан autoDeployTrigger: checksPass. Существующий Blueprint нужно синхронизировать при изменениях настроек; push исходного кода сам по себе не является доказательством изменения Build Command. Deploy b79ebbb и работа облачной модели после него подтверждены.

## Проверка

- https://fittrack-ai-api.onrender.com/health — доступность процесса.
- https://fittrack-ai-api.onrender.com/model-status — этап загрузки и ready.
- https://fittrack-ai-api.onrender.com/docs — Swagger.
- POST /analyze-note с JSON {"text":"Отличная тренировка"} — фактический ML-инференс.

В успешном ML-ответе source=huggingface. Fallback явно возвращает source=fallback, model_name=keyword-heuristic и score=null. Три успешных облачных ответа сохранены в cloud_verification.json. При холодном старте первый запрос может выполняться существенно дольше повторных.

## Docker и хранение

Локальная проверка: docker build -t fittrack-ai . и docker run --rm -p 8000:8000 fittrack-ai. Dockerfile использует общие зависимости; CPU-настройка Render выполняется отдельным build-скриптом.

Web: https://fittrack-ai-6c7ekxfbwetyiarrkanclg.streamlit.app/. Web-сессия и публичный API имеют разные SQLite-хранилища. Постоянство данных после перезапуска не гарантируется; для постоянного многопользовательского сервиса потребуется отдельная БД и авторизация.
