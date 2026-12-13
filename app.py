"""Streamlit user interface for FitTrack AI."""

from datetime import date
from pathlib import Path
from uuid import uuid4
from pydantic import ValidationError

import pandas as pd
import streamlit as st

from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.analytics import exercise_summary, estimated_one_rep_max, training_advice, weekly_volume
from src.fittrack_ai.model_service import NoteAnalyzer
from src.fittrack_ai.schemas import TrainingCreate


st.set_page_config(page_title="FitTrack AI", page_icon="🏋️", layout="wide")
st.title("FitTrack AI")
st.caption("Учет тренировок и анализ прогресса пользователя")

with st.expander("Как пользоваться приложением", expanded=True):
    st.markdown(
        """
        **1. Добавьте тренировку.** Укажите дату занятия, упражнение, подходы, повторения и рабочий вес.

        **2. Оцените самочувствие.** Шкала от 1 до 5 нужна для сравнения нагрузки с субъективным состоянием.

        **3. Напишите заметку.** Например: `Было тяжело, устал после последнего подхода`.

        **4. Изучите аналитику.** Объём считается как `подходы × повторения × вес`. Записи и графики обновятся после сохранения.
        """
    )

if 'session_id' not in st.session_state:
    st.session_state.session_id = uuid4().hex
data_dir = Path('data/sessions')
data_dir.mkdir(parents=True, exist_ok=True)
database_path = data_dir / f'{st.session_state.session_id}.db'
st.sidebar.header('Ваш дневник')
st.sidebar.info('Данные разделены по сессиям браузера. После закрытия сессии или перезапуска облака история может исчезнуть. Скачивайте CSV для сохранения.')
repository = TrainingRepository(database_path)

@st.cache_resource
def get_analyzer():
    return NoteAnalyzer()

analyzer = get_analyzer()
if st.sidebar.button('Загрузить пример дневника', disabled=bool(repository.list())):
    from examples.seed_demo_data import seed
    seed(database_path)
    st.rerun()
st.sidebar.markdown('[Документация API](https://fittrack-ai-api.onrender.com/docs)')
st.sidebar.caption('Web-дневник хранится в вашей сессии. Публичный API — отдельный демонстрационный сервис.')
backup = st.sidebar.file_uploader('Восстановить CSV из FitTrack AI', type=['csv'])
if backup is not None and st.sidebar.button('Добавить записи из CSV'):
    try:
        imported = pd.read_csv(backup)
        if len(imported) > 1000:
            raise ValueError('За один раз можно импортировать не больше 1000 записей.')
        imported = imported.fillna({'note': ''})
        restored = [TrainingCreate.model_validate(row) for row in imported.to_dict('records')]
        for record in restored:
            repository.add(record)
        st.sidebar.success(f'Добавлено записей: {len(restored)}. Повторный импорт добавит дубликаты.')
    except (ValidationError, ValueError, KeyError) as error:
        st.sidebar.error(f'CSV не загружен: проверьте формат выгрузки FitTrack AI. {error}')

with st.form("training_form", clear_on_submit=True):
    st.subheader("Добавить тренировку")
    col1, col2, col3 = st.columns(3)
    workout_date = col1.date_input("Дата", value=date.today())
    exercise = col1.text_input("Упражнение", placeholder="Например, приседания", max_chars=120, help="Одно упражнение на одну запись. Для следующего упражнения сохраните отдельную запись.")
    sets = col2.number_input("Подходы", min_value=0, max_value=100, value=3, help="Количество рабочих подходов.")
    repetitions = col2.number_input("Повторения в подходе", min_value=0, max_value=1000, value=10, help="Среднее число повторений в одном подходе.")
    weight_kg = col2.number_input("Рабочий вес, кг", min_value=0.0, max_value=10000.0, value=20.0, step=2.5, help="Вес снаряда. Для упражнений без веса укажите 0.")
    duration_min = col3.number_input("Длительность упражнения, мин", min_value=0.0, max_value=1440.0, value=10.0, help="Время выполнения этого упражнения с отдыхом. Оно не входит в расчёт силового объёма.")
    mood = col3.slider("Самочувствие", 1, 5, 3, help="1 — очень плохо, 5 — отлично.")
    note = st.text_area("Заметка после тренировки", placeholder="Например: техника была стабильной, но последние подходы дались тяжело.", max_chars=2000)
    submitted = st.form_submit_button("Сохранить")

if submitted:
    if not exercise.strip():
        st.error("Укажите упражнение")
    else:
        item = repository.add(TrainingCreate(date=workout_date, exercise=exercise.strip(), sets=sets, repetitions=repetitions, weight_kg=weight_kg, duration_min=duration_min, mood=mood, note=note))
        one_rm = estimated_one_rep_max(item.weight_kg, item.repetitions)
        st.success(f"Тренировка сохранена. Объём: {item.volume_kg:.0f} кг. Ориентировочный 1ПМ: {one_rm:.1f} кг")
        st.session_state.last_note = note

items = repository.list()
stats = repository.statistics()
st.divider()
st.subheader("Сводка прогресса")
metrics = st.columns(4)
metrics[0].metric("Записей упражнений", stats["training_count"])
metrics[1].metric("Общий объём", f"{stats['total_volume_kg']:.0f} кг")
metrics[2].metric("Среднее самочувствие", f"{stats['average_mood']:.1f}/5")
metrics[3].metric("Упражнений", len({item.exercise for item in items}))
st.caption('Запись — одно упражнение с одинаковым рабочим весом. Для разных весов создавайте отдельные записи. Вес 0 даёт нулевой силовой объём; повторения и длительность сохраняются в истории.')

if items:
    frame = pd.DataFrame([item.model_dump() for item in items])
    frame["date"] = pd.to_datetime(frame["date"])
    tab_dashboard, tab_history, tab_exercises = st.tabs(["Динамика", "История", "Упражнения"])
    with tab_dashboard:
        st.caption('Один день может содержать несколько упражнений. Недельный объём суммирует силовые записи; он не измеряет качество тренировки.')
        st.subheader("Недельный объём")
        weekly = pd.DataFrame(weekly_volume(items))
        if not weekly.empty:
            weekly["week"] = pd.to_datetime(weekly["week"])
            st.line_chart(weekly.set_index("week")["volume_kg"])
        st.subheader("Рекомендации")
        for message in training_advice(items):
            st.write(f"• {message}")
        st.caption("Рекомендации носят информационный характер и не заменяют консультацию специалиста.")
        st.subheader('Самочувствие по дням')
        st.line_chart(frame.groupby('date')['mood'].mean())
    with tab_history:
        st.subheader("История тренировок")
        min_date = frame["date"].min().date()
        max_date = frame["date"].max().date()
        selected_range = st.date_input("Период", (min_date, max_date), min_value=min_date, max_value=max_date)
        if isinstance(selected_range, tuple) and len(selected_range) == 2:
            filtered = frame[frame["date"].dt.date.between(selected_range[0], selected_range[1])]
        else:
            filtered = frame
        exercise_filter = st.selectbox('Фильтр упражнения', ['Все упражнения'] + sorted(frame.exercise.unique()))
        if exercise_filter != 'Все упражнения':
            filtered = filtered[filtered.exercise == exercise_filter]
        columns_ru = {'date':'Дата','exercise':'Упражнение','sets':'Подходы','repetitions':'Повторения','weight_kg':'Вес, кг','volume_kg':'Объём, кг','mood':'Самочувствие','note':'Заметка'}
        st.dataframe(filtered[list(columns_ru)].rename(columns=columns_ru), use_container_width=True, hide_index=True)
        csv = filtered.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Скачать выбранные записи CSV", csv, "fittrack_history.csv", "text/csv")
        identifier = st.selectbox('Запись для удаления', options=[item.id for item in items], format_func=lambda value: next(f'{item.date} — {item.exercise} (№{item.id})' for item in items if item.id == value))
        confirm = st.checkbox('Подтверждаю удаление выбранной записи')
        if st.button('Удалить запись', disabled=not confirm):
            repository.delete(identifier)
            st.rerun()
    with tab_exercises:
        st.subheader("Прогресс по упражнениям")
        st.caption('1ПМ — приблизительный максимальный вес на одно повторение по формуле Эпли. Наиболее полезен для 2–10 повторений; не используйте его как предписание нагрузки.')
        summary = pd.DataFrame(exercise_summary(items)).rename(columns={'exercise':'Упражнение','sessions':'Записей','best_volume_kg':'Лучший объём, кг','latest_volume_kg':'Последний объём, кг','estimated_1rm_kg':'Оценка 1ПМ, кг'})
        st.dataframe(summary, use_container_width=True, hide_index=True)
        chosen = st.selectbox('Упражнение для графика', sorted(frame.exercise.unique()))
        progress = frame[frame.exercise == chosen].sort_values('date').set_index('date')
        st.write('Рабочий вес, кг')
        st.line_chart(progress['weight_kg'])
        st.write('Силовой объём, кг')
        st.line_chart(progress['volume_kg'])
else:
    st.info("Добавьте первую тренировку по форме выше. После сохранения здесь появятся объём, график, рекомендации и история.")

st.divider()
st.subheader('Анализ заметки с помощью ИИ')
st.write('Готовая модель определяет тональность русского текста: положительную, нейтральную или отрицательную. Она не определяет травмы и не составляет тренировочную программу.')
analysis_text = st.text_area('Текст для ML-анализа', value=st.session_state.get('last_note', ''), max_chars=2000)
if st.button('Проанализировать заметку', disabled=not analysis_text.strip()):
    with st.spinner('Первый запуск может занять время: загружается готовая модель…'):
        result = analyzer.analyze(analysis_text)
    labels = {'POSITIVE':'Положительная', 'NEUTRAL':'Нейтральная', 'NEGATIVE':'Отрицательная'}
    st.write('Тональность:', labels.get(result['label'].upper(), result['label']))
    if result['source'] == 'huggingface':
        st.success(f"Предварительно обученная модель: {result['model_name']}")
        st.caption(f"Оценка класса: {result['score']:.3f}. Это не оценка здоровья или интенсивности тренировки.")
    else:
        st.warning('Модель недоступна. Показана только эвристика по словам, без ML-уверенности. Это не демонстрация работы нейросети.')
