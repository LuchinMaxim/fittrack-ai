# Что остаётся перед сдачей

3. Открыть ноутбук: https://colab.research.google.com/github/LuchinMaxim/fittrack-ai/blob/main/notebooks/model_demo.ipynb — выполнить ячейки в Colab и сохранить личную копию с результатами. Локально ячейки уже выполнены, результаты включены в файл.
4. В Render проверить FITTRACK_MODEL=cointegrated/rubert-tiny-sentiment-balanced и FITTRACK_LOAD_MODEL=true. Применить Blueprint с autoDeployTrigger: checksPass или выбрать автоматический deploy после успешных CI checks в панели. Ручной deploy кода не подтверждает изменение настроек.
   Для CPU-сборки Build Command должна быть `bash tools/render_build.sh`. Подробности диагностики: [render_diagnostics.md](render_diagnostics.md).
5. Проверить POST /analyze-note и показать source=huggingface. Fallback и таймаут не закрывают требование облачного ML. На текущей проверке облачный ML не подтверждён.
6. После обновления облака добавить фактические снимки интерфейса/ответа модели в отчёт или показать их на живой демонстрации. Не выдавать локальный запуск за облачный.

Файлы для сдачи: deliverables/FitTrack_AI_report.docx и deliverables/FitTrack_AI_presentation.pptx. До проверки облачного ML это подготовленные версии для завершения, а не полностью принятый комплект.
