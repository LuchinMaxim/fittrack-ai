# Диагностика облачной модели

## Результат исправления

После deploy b79ebbb с CPU-only PyTorch работа облачной модели подтверждена: POSITIVE, NEGATIVE и NEUTRAL получены с source=huggingface, /model-status вернул ready=true. Повторная проверка сохранена в cloud_verification.json. Первый успешный запрос с загрузкой занял около 41 секунды, тёплые запросы при повторной проверке — 0,30–0,49 секунды. Причина прежнего перезапуска остаётся вероятно связанной с ресурсами; без события OOM нельзя утверждать точный механизм. Ниже сохранена история диагностики, а не текущая неисправность.

## Уточнение по новому фрагменту журнала

14 декабря: importing_runtime начался в 00:50:15 UTC, loading_tokenizer — в 00:51:12 UTC, loading_weights — в 00:51:14 UTC. В 00:51:21 UTC Render сообщил Instance restarted. Значит, загрузчик дошёл до весов, но процесс перезапущен до ready и ответа модели. Python traceback и явной отметки Out of memory в представленном фрагменте нет. Превышение памяти вероятно, но окончательно проверяется по Events/Metrics сервиса.

Для снижения затрат добавлен tools/render_build.sh: он устанавливает CPU-only PyTorch 2.6.0 из официального индекса https://download.pytorch.org/whl/cpu и затем общие зависимости. Тот же сценарий выполняется в GitHub Actions. После установки проверяется torch.version.cuda is None. Команда соответствует официальной инструкции https://pytorch.org/get-started/previous-versions/ . Модель и её веса остаются прежними, fallback не используется как замена исправлению.

В Render Build Command должна быть команда `bash tools/render_build.sh`. Для Blueprint нужно синхронизировать render.yaml; один push кода не доказывает обновления настроек. После сборки в журнале ожидается ML_RUNTIME torch=2.6.0+cpu cuda=None. Runtime-логи дополнены ML_MEMORY с пиковым RSS в MiB на этапах загрузки. Эти данные позволяют оценить память, но успешный deploy всё ещё не подтверждает инференс.

## Предыдущая проверка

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
