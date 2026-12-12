# Развертывание

## Быстрая проверка API в Docker

```powershell
docker build -t fittrack-ai .
docker run --rm -p 8000:8000 fittrack-ai
```

После запуска откройте `http://localhost:8000/docs`.

## Облачная платформа

Файл `render.yaml` в корне репозитория содержит готовую конфигурацию Render: Python-сервис, ветку `main`, команду сборки, команду запуска и health check `/health`.

Для учебной демонстрации подойдёт Render, Railway или аналогичная PaaS-платформа. Для API укажите команду запуска:

```text
uvicorn src.fittrack_ai.api:app --host 0.0.0.0 --port $PORT
```

Подключите GitHub-репозиторий и включите автоматический deploy только после успешного workflow `Tests`. Streamlit-интерфейс можно разместить отдельно на Streamlit Community Cloud командой `streamlit run app.py`.

SQLite сохраняет данные локально в контейнере, поэтому для постоянного хранения в публичном облаке потребуется PostgreSQL или облачное хранилище. Для текущего учебного прототипа SQLite подходит для демонстрации.
