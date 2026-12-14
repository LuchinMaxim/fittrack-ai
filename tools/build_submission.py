"""Create the report from the retained university DOCX cover and section geometry."""
from pathlib import Path
from copy import deepcopy
import hashlib
import textwrap
import json
import ast
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
cloud = json.loads((ROOT / 'docs/cloud_verification.json').read_text(encoding='utf-8'))
assert all(row['response']['source'] == 'huggingface' for row in cloud['examples'])
doc = Document(ROOT / '.build/reference.docx')
body = doc.element.body
# Preserve the real cover, logo/table, styles and section geometry of the supplied template.
cut = next(p._p for p in doc.paragraphs if p.text.strip() == 'СОДЕРЖАНИЕ')
index = list(body).index(cut)
for element in list(body)[index:]:
    if element.tag != qn('w:sectPr'):
        body.remove(element)
replacements = {
    'тема «Тема из задания»': 'тема «Информационная система учета тренировок и анализа пользовательских заметок FitTrack AI»',
    'Фамилия Имя Отчество': 'Лучин Максим Денисович',
    'обучающийся I курса группы ИВТм-1-24': 'обучающийся I курса группы ИИНм-1-26',
    'по дисциплине «Проектный практикум»': 'по дисциплине «Программная Инженерия»',
    'Казань, 2024 г.': 'Казань, 2026 г.',
}
for p in doc.paragraphs:
    for old, new in replacements.items():
        if old in p.text:
            p.text = p.text.replace(old, new)
    # Preserve the one-page title layout while allowing the longer project title.
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1
    for run in p.runs:
        run.font.size = Pt(12 if p.text.strip() else 5)
for style_name in ['Normal', 'Default', 'Heading 1', 'Heading 2', 'Heading 3', 'Title']:
    if style_name not in doc.styles:
        doc.styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
    style = doc.styles[style_name]
    style.font.name = 'Times New Roman'
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.size = Pt(14 if style_name not in ['Heading 1', 'Title'] else 16)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.15

def p(text, style=None):
    para = doc.add_paragraph(text, style)
    if style is None:
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para.paragraph_format.first_line_indent = Pt(35.4)
    return para

def h(text, level=1):
    para = doc.add_heading(text, level)
    para.paragraph_format.keep_with_next = True
    return para

seen_titles=set()
def page(title):
    doc.add_page_break()
    if title in seen_titles:
        p(title + '  Продолжение').runs[0].bold=True
    else:
        h(title)
        seen_titles.add(title)

toc_title=doc.add_paragraph('СОДЕРЖАНИЕ', 'TOC Heading')
for run in toc_title.runs:
    run.font.color.rgb=RGBColor(0,0,0)
    run.font.bold=True
    run.font.size=Pt(16)
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'TOC \\o "1-2" \\h \\z \\u')
doc.add_paragraph()._p.append(field)
page('ВВЕДЕНИЕ')
p('Данная работа посвящена разработке учебного прототипа FitTrack AI для учета тренировочных записей и анализа текстовых заметок пользователя. Предметная область связана с информационными системами учета и анализа данных тренировок. Основная задача курса заключается в использовании готовой модели машинного обучения в приложении, доступном по сети, с тестированием и публикацией кода.')
p('Дневник тренировок помогает сохранять рабочие веса, подходы, повторения и субъективное самочувствие. Без структурированного учета трудно сопоставлять нагрузку за разные периоды. Числовые показатели дополняются свободными заметками, анализ которых требует обработки естественного языка. В проекте эта задача решается предварительно обученной моделью тональности русского текста.')
p('Цель работы — разработать Web-приложение и API для учета тренировочных данных, расчета показателей прогресса и классификации тональности заметок с использованием готовой нейросетевой модели.')
p('Для достижения цели рассмотрены готовые модели и инструменты разработки; реализованы валидация, SQLite-репозиторий, аналитика, Streamlit-интерфейс и FastAPI; подготовлены тесты, CI, конфигурация облачного развертывания и Colab-демонстрация. Собственное обучение модели не выполнялось.')
p('Результат является учебным MVP. Он не выполняет медицинскую диагностику, не распознаёт технику упражнений и не назначает индивидуальную тренировочную программу. Предложения по наблюдаемой нагрузке формируются обычными правилами отдельно от нейросети.')
page('1 ОБЗОРНАЯ ЧАСТЬ')
h('1.1 Обзор задачи учета тренировок', 2)
p('Пользователь записывает одно упражнение с одинаковым рабочим весом. Данные записи: дата, название упражнения, подходы, повторения в подходе, рабочий вес в килограммах, длительность выполнения, самочувствие от 1 до 5 и необязательная заметка. Несколько упражнений одного дня образуют дневник занятия, но отдельной сущности тренировки с набором упражнений в текущем прототипе нет.')
p('Силовой объем рассчитывается как V = S × R × W, где S — число подходов, R — число повторений, W — рабочий вес. Для 3 подходов по 8 повторений с 60 кг объем равен 1440 кг. Этот показатель пригоден для сравнения сопоставимых записей одного упражнения; он не учитывает амплитуду, темп и качество техники.')
p('Для ориентировочной оценки одноповторного максимума используется формула Эпли: 1ПМ = W × (1 + R / 30). Для одного повторения возвращается сам рабочий вес. При 60 кг и 8 повторениях оценка составляет 76 кг. Оценка наиболее полезна для небольшого числа повторений и не служит предписанием поднимать рассчитанный вес.')
p('Базовые альтернативы — бумажный дневник и электронная таблица. Они позволяют хранить данные, но требуют ручной подготовки графиков и не предоставляют встроенную классификацию текста. FitTrack AI объединяет ввод, визуализацию, экспорт и ML-анализ. Для бизнеса прототип может стать модулем тренерской платформы; учет клиентов, роли тренера и авторизация относятся к дальнейшему развитию.')
h('1.2 Обзор предварительно обученных моделей', 2)
p('Рассматривалась большая модель blanchefort/rubert-base-cased-sentiment и компактная cointegrated/rubert-tiny-sentiment-balanced. Большая модель в облачном прототипе сопровождалась долгой загрузкой; точная причина ошибки контейнера без его логов не установлена. Компактная модель выбрана для снижения вычислительных требований, а не на основании проведенного сравнения точности.')
page('1 ОБЗОРНАЯ ЧАСТЬ')
h('1.2.1 Выбранная модель и ограничения', 3)
p('Модель cointegrated/rubert-tiny-sentiment-balanced опубликована в Hugging Face и дообучена автором для классификации коротких русскоязычных текстов на negative, neutral и positive. По официальной карточке использована коллекция датасетов анализа тональности Сметанина с приведением к трём классам и балансировкой источников и классов [1].')
p('Приложение использует AutoTokenizer и AutoModelForSequenceClassification. Токенизатор преобразует текст в входные тензоры и ограничивает длину до 512 токенов. В режиме inference_mode вычисляются логиты; sigmoid и выбор максимального значения следуют примеру в карточке модели. Оценки классов не обязаны суммироваться в единицу. Значение score не является оценкой здоровья и не доказывает корректность вывода.')
p('Положительная эмоциональная окраска может сопровождать чрезмерную нагрузку, а слово «тяжело» не всегда означает недовольство. Поэтому модель анализирует именно тональность текста, а не утомление или вероятность травмы. В Colab подготовлен небольшой авторский набор примеров для ручного сопоставления предсказанных и ожидаемых классов; он не заменяет независимую проверку качества на спортивных заметках.')
h('1.3 Обзор инструментов создания приложения', 2)
p('Для пользовательского интерфейса выбран Streamlit [2]: он позволяет строить формы, графики и таблицы в Python. Django подходит для приложений с развитой моделью аккаунтов и административным интерфейсом, но потребовал бы большего объема Web-разработки. Для API выбран FastAPI [3], предоставляющий валидацию Pydantic и документацию OpenAPI. Flask также позволяет создавать API, однако схемы и документацию пришлось бы настраивать отдельно.')
p('SQLite используется в учебном прототипе без отдельного сервера БД. Для автоматических проверок применяются pytest и Streamlit AppTest. GitHub хранит исходные файлы и запускает CI; Streamlit Community Cloud и Render предоставляют сетевой доступ. Эти технологии соответствуют тематике курса, но не заменяют постоянную БД и контроль доступа для коммерческого продукта.')
page('2 РАЗРАБОТКА ПРИЛОЖЕНИЯ ИСКУССТВЕННОГО ИНТЕЛЛЕКТА')
h('2.1 Описание функций приложения', 2)
p('Главная страница содержит инструкцию, форму записи упражнения и подсказки к полям. После сохранения отображаются объем и оценка 1ПМ. Пустое название упражнения, недопустимые числовые значения, NaN и бесконечность отклоняются. Для упражнений с нулевым весом силовой объем равен нулю, но запись сохраняется.')
p('Сводка показывает число записей, общий объем, среднее самочувствие и количество упражнений. Во вкладке «Динамика» доступны недельный объем и самочувствие по датам. Во вкладке «История» реализованы фильтры по периоду и упражнению, скачивание CSV и удаление с подтверждением. Вкладка «Упражнения» содержит лучшие и последние показатели, оценку 1ПМ и отдельные графики веса и объема.')
p('В боковой панели можно загрузить пример дневника и восстановить CSV. Восстановление добавляет записи, поэтому повторный импорт способен создать дубликаты. Перед записью импортированные строки проходят проверку схемы. Web-дневники разделены случайными идентификаторами сессий; эта мера не является полноценной системой аккаунтов.')
p('ML-анализ вызывается отдельной кнопкой и не блокирует сохранение тренировки. Пользователь получает русскоязычную метку тональности, название модели и оценку класса. При недоступности модели показывается явное предупреждение о резервном режиме. Fallback возвращает keyword-heuristic, source=fallback и score=null; такой результат не считается нейросетевым инференсом.')
h('2.2 Описание архитектуры приложения', 2)
p('Браузер взаимодействует с Streamlit, который использует общие модули репозитория, аналитики и модели. Отдельный FastAPI предоставляет те же сервисные возможности HTTP-клиентам. У Web и API разные SQLite-хранилища. В текущей реализации Streamlit не обращается к Render API: это два интерфейса поверх общих исходных модулей, а не синхронизированные клиенты единой базы.')
page('2 РАЗРАБОТКА ПРИЛОЖЕНИЯ ИСКУССТВЕННОГО ИНТЕЛЛЕКТА')
h('2.3 Реализация и запуск', 2)
p('Основные файлы: app.py — интерфейс; schemas.py — проверка входных данных; database.py — SQLite; calculations.py и analytics.py — расчеты и агрегации; model_service.py — адаптер готовой модели; api.py — маршруты FastAPI. Тесты размещены в tests, документация — в docs, демонстрационный ноутбук — в notebooks.')
p('Для локального запуска создают виртуальное окружение командой python -m venv .venv, активируют его и устанавливают зависимости: python -m pip install -r requirements.txt. Интерфейс запускается командой python -m streamlit run app.py; API — python -m uvicorn src.fittrack_ai.api:app --reload. Документация API открывается по адресу http://127.0.0.1:8000/docs.')
table = doc.add_table(rows=1, cols=2)
table.style = 'Table Grid'
table.rows[0].cells[0].text = 'Метод и маршрут'
table.rows[0].cells[1].text = 'Назначение'
for method, desc in [('GET /health','Проверка доступности процесса'),('POST /trainings','Добавление записи и расчет объема'),('GET /trainings','История записей API'),('GET /statistics','Общие показатели всей базы'),('GET /analytics','Недельный объем и сводка упражнений'),('POST /analyze-note','Классификация тональности заметки')]:
    row=table.add_row().cells; row[0].text=method; row[1].text=desc
p('Пример запроса анализа: POST /analyze-note с JSON {"text":"Отличная тренировка, я доволен!"}. При успешном запуске модели возвращается source=huggingface. Оценка класса зависит от текста и версии весов; фиксированное значение в примере не задается.')
p('Модель загружается лениво и затем повторно используется. Переменные FITTRACK_MODEL и FITTRACK_LOAD_MODEL управляют выбором модели и разрешением загрузки. На ресурсно ограниченном облачном экземпляре требуется проверить время первого запуска и доступ к Hugging Face. Endpoint /model-status показывает текущий этап загрузки без запуска модели. В журнале фиксируются ML_STAGE и время инференса без текста заметок. Ошибка загрузки обрабатывается явно; успешный /health не подтверждает работоспособность модели.')
page('3 ОРГАНИЗАЦИЯ РАЗРАБОТКИ И ТЕСТИРОВАНИЯ')
h('3.1 Репозиторий с кодом', 2)
p('Публичный репозиторий: https://github.com/LuchinMaxim/fittrack-ai. Код разделен на функциональные модули; история Git фиксирует основные этапы: первоначальную реализацию, облачную конфигурацию, исправления ML-загрузчика и расширение аналитики. README содержит запуск и известные ограничения.')
p('Автор проекта — Лучин Максим Денисович, группа ИИНм-1-26. Руководитель — Хамитов Ренат Минзашарифович. Разработка организована через Git: изменения исходного кода, тестов и документации сохраняются отдельными коммитами в публичном репозитории LuchinMaxim/fittrack-ai.')
h('3.2 Тестирование системы', 2)
p('Автоматические тесты охватывают расчет силового объема и 1ПМ, недельную агрегацию, операции SQLite, статистику для более чем 100 записей, валидацию текста и нечисловых значений, API и интерфейс. Streamlit AppTest проверяет инструкцию, демоданные, сохранение, фильтр, удаление и разделение посетителей. На последнем подтвержденном прогоне выполнены 22 теста.')
p('Тесты модели с подставным классификатором проверяют программный контракт, но не качество нейросети. Реальный инференс проверен локально, отдельным шагом GitHub Actions и через облачный API Render. В каждом случае проверяется source=huggingface. Colab-ноутбук содержит локально полученные результаты шести примеров и позволяет воспроизвести запуск в Google Colab. Выполнение в личном аккаунте Google не подменяется локальным запуском.')
h('3.3 Непрерывная интеграция', 2)
p('Файл .github/workflows/tests.yml запускается при push и pull_request в main. CI устанавливает CPU-only PyTorch и общие зависимости, запускает flake8 и 22 теста pytest. В unit-тестах загрузка весов отключена. Затем отдельный шаг Verify real pretrained CPU inference включает модель, получает реальный ответ и требует source=huggingface. Такой запуск успешно выполнен для коммита b79ebbb; результаты доступны в GitHub Actions. Проверка Colab остаётся отдельной контрольной точкой.')
page('3 ОРГАНИЗАЦИЯ РАЗРАБОТКИ И ТЕСТИРОВАНИЯ')
h('3.4 Развертывание приложения в облаке', 2)
p('Web: https://fittrack-ai-6c7ekxfbwetyiarrkanclg.streamlit.app/. API: https://fittrack-ai-api.onrender.com/. Swagger: https://fittrack-ai-api.onrender.com/docs. Облачные сервисы связаны с репозиторием GitHub. render.yaml описывает Python-сервис, сборку, команду uvicorn и health check.')
p('Конфигурация Render содержит autoDeployTrigger: checksPass для запуска deploy после успешных проверок [6]. Сборка выполняется командой bash tools/render_build.sh: сначала устанавливается PyTorch 2.6.0+cpu из официального индекса, затем общие зависимости. Наличие CPU-сборки проверяется по torch.version.cuda is None. В панели Render подтверждён успешный deploy b79ebbb с триггером Auto-Deploy. Проверка блокировки deploy при намеренно сломанном CI отдельно не выполнялась.')
p('После перехода на CPU-only сборку облачный ML-инференс подтвержден запросами к /analyze-note. Все три демонстрационных ответа содержат source=huggingface и имя cointegrated/rubert-tiny-sentiment-balanced. Endpoint /model-status вернул phase=ready, ready=true и last_error_type=null. Первый подтвержденный запрос с загрузкой занял около 41 секунды; последующие запросы выполнялись менее секунды. Холодный старт облачного экземпляра может увеличить задержку.')
doc.add_page_break()
h('3.5 Примеры проверки приложения', 2)
p('Проверочный сценарий: загрузить демоданные, сохранить приседания 3 × 8 × 60, получить объем 1440 кг и оценку 1ПМ 76 кг; открыть историю, отфильтровать упражнение, выгрузить CSV, проверить удаление записи. Отдельно восстановить выгрузку в новой сессии. API проверяется через Swagger запросами /health, /trainings, /statistics, /analytics и /analyze-note.')
p('Проверка облачного ML выполнена повторно 14.12.2026. Точные запросы, ответы и время сохранены в docs/cloud_verification.json. Ниже приведены фактические результаты. Значения score относятся к выбранному классу и не оценивают здоровье пользователя.')
results = doc.add_table(rows=1, cols=4)
results.style = 'Table Grid'
for cell, value in zip(results.rows[0].cells, ['Заметка', 'Класс', 'Score', 'Время, с']):
    cell.text=value
for row in cloud['examples']:
    cells=results.add_row().cells
    for cell,value in zip(cells,[row['text'], row['response']['label'], f"{row['response']['score']:.4f}",f"{row['elapsed_seconds']:.3f}"]):
        cell.text=value
for row in results.rows:
    for cell in row.cells:
        for para in cell.paragraphs:
            para.paragraph_format.line_spacing=1
            para.paragraph_format.space_after=Pt(4)
            for run in para.runs: run.font.size=Pt(11)
p('Во всех строках source=huggingface. Три выбранных примера демонстрируют техническую работоспособность сервиса, но не доказывают точность на независимой спортивной выборке. При смешанной эмоциональной окраске и специальных спортивных выражениях возможны ошибки. Резервный режим по ключевым словам не использовался в этих ответах.')
p('Пример структуры успешного ответа: {"label":"NEGATIVE","score":0.8702,"source":"huggingface","model_name":"cointegrated/rubert-tiny-sentiment-balanced"}. Содержимое ответа получено через опубликованный API, а не локально с подставным классификатором.')
page('ЗАКЛЮЧЕНИЕ')
p('Разработан прототип FitTrack AI, объединяющий учет упражнений, анализ числовых показателей и ML-классификацию пользовательских заметок. Реализованы Streamlit, FastAPI, SQLite, аналитика, CSV, автоматические тесты и GitHub Actions. Подготовлены конфигурация Render и переносимый Colab-ноутбук.')
p('Работа связана с темой разработки информационной системы учета и анализа данных тренировок пользователей. Применение готовой нейросети обосновано для текстовой части данных; числовые показатели вычисляются прозрачными формулами. Разделение этих механизмов позволяет корректно объяснить роль машинного обучения.')
p('Техническая проверка подтвердила доступ к предварительно обученной модели в облаке: Render вернул три результата с source=huggingface, а GitHub Actions выполнил unit-тесты и реальный CPU-инференс. Colab-ноутбук опубликован с локально полученными результатами; для соответствующей контрольной точки его необходимо выполнить и сохранить в Google Colab. Дальнейшее развитие включает постоянную БД, аккаунты, связанный клиент API и оценку качества модели на отдельной выборке тренировочных заметок.')
page('СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ')
sources = [
    'Карточка модели cointegrated/rubert-tiny-sentiment-balanced. URL: https://huggingface.co/cointegrated/rubert-tiny-sentiment-balanced',
    'Streamlit Documentation. URL: https://docs.streamlit.io/',
    'FastAPI Documentation. URL: https://fastapi.tiangolo.com/',
    'Transformers Documentation. URL: https://huggingface.co/docs/transformers/',
    'GitHub Actions Documentation. URL: https://docs.github.com/en/actions',
    'Render Blueprint specification. URL: https://render.com/docs/blueprint-spec',
    'Исходные материалы дисциплины: требования к проектам, модули 1–5, шаблоны отчёта и презентации КГЭУ.',
]
for i, source in enumerate(sources, 1):
    para=p(f'{i}. {source}. Для электронных ресурсов дата обращения: 14.12.2026.')
    para.alignment=WD_ALIGN_PARAGRAPH.LEFT
page('ПРИЛОЖЕНИЕ 1 КЛЮЧЕВЫЕ ФРАГМЕНТЫ КОДА')
p('Полный код опубликован на GitHub. Ниже приведены сокращённые фрагменты без вспомогательных обработчиков.')
for file, function in [('src/fittrack_ai/calculations.py','training_volume'),('src/fittrack_ai/model_service.py','classify')]:
    p(file).runs[0].bold=True
    source=(ROOT/file).read_text(encoding='utf-8-sig')
    node=next(node for node in ast.walk(ast.parse(source)) if isinstance(node,ast.FunctionDef) and node.name == function)
    lines=source.splitlines()[node.lineno-1:node.end_lineno]
    lines=textwrap.dedent('\n'.join(lines)).splitlines()
    lines=[segment for line in lines for segment in (textwrap.wrap(line, width=85, subsequent_indent='    ', replace_whitespace=False) or [''])]
    for line in lines:
        para=doc.add_paragraph(line)
        para.paragraph_format.space_after=Pt(0)
        para.paragraph_format.line_spacing=1
        for run in para.runs: run.font.name='Consolas'; run.font.size=Pt(9)
p('Colab: https://colab.research.google.com/github/LuchinMaxim/fittrack-ai/blob/main/notebooks/model_demo.ipynb')
# Black headings and real page-number field; cover is unnumbered.
for section in doc.sections:
    section.different_first_page_header_footer=True
    footer=section.footer.paragraphs[0]
    footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
doc.save(ROOT/'deliverables/FitTrack_AI_report.docx')
(ROOT/'.build/artifact.md').write_text('Reference: .build/reference.docx\nSHA256: '+hashlib.sha256((ROOT/'.build/reference.docx').read_bytes()).hexdigest()+'\nPreserve: cover logo/table, page geometry, source styles. Editable: title metadata and body after Contents. Reflow allowed for the expanded technical report. Unknown metadata explicitly bracketed.\n',encoding='utf-8')
print('report created')
