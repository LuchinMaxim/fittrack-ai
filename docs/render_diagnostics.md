# Диагностика облачной модели

Присланный фрагмент журнала за 14 декабря содержит успешные GET /health и последовательность Shutting down → Application shutdown complete → Finished server process. Это штатное завершение процесса. Причина остановки в этом фрагменте не указана. Записей POST /analyze-note и исключений загрузки весов нет. Вывод о нехватке памяти по этим данным не подтверждается.

Повторная HTTP-проверка: /openapi.json ответил 200; первый /health и запрос /analyze-note превысили клиентские таймауты. Холодный старт, сетевые проблемы загрузки, импорт библиотек и нехватка ресурсов остаются предположениями.

В новой версии GET /model-status не загружает веса и возвращает имя модели, enabled, ready, phase и тип последней ошибки. Возможные этапы:

- disabled — загрузка выключена переменной FITTRACK_LOAD_MODEL;
- not_loaded — модель ещё не запрашивалась;
- importing_runtime — импорт PyTorch и Transformers;
- loading_tokenizer — получение токенизатора;
- loading_weights — получение весов;
- ready — веса загружены;
- failed — исключение загрузки; тип доступен в last_error_type, детали в Render Logs.

После deploy открыть /model-status, один раз отправить POST /analyze-note и затем проверить статус и Render Logs за тот же момент. В логах искать ML_STAGE, ML_READY, ML_INFERENCE_START, ML_INFERENCE_DONE и traceback. Текст заметок не журналируется. Если процесс прервётся без traceback, проверить события сервиса.

Состояние ready подтверждает только загрузку. Выполнение ML подтверждается ответом /analyze-note с source=huggingface. Для существующего сервиса переменные проверяются в Render Environment: FITTRACK_MODEL=cointegrated/rubert-tiny-sentiment-balanced, FITTRACK_LOAD_MODEL=true. Старый FITTRACK_MODEL_TIMEOUT удалён из YAML, потому что текущий загрузчик его не использует.
