"""Streamlit user interface for FitTrack AI."""

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from src.fittrack_ai.database import TrainingRepository
from src.fittrack_ai.model_service import NoteAnalyzer
from src.fittrack_ai.schemas import TrainingCreate


st.set_page_config(page_title="FitTrack AI", page_icon="🏋️", layout="wide")
st.title("FitTrack AI")
st.caption("Учет тренировок и анализ заметок пользователя")

database_path = Path(st.sidebar.text_input("Файл базы данных", "fittrack.db"))
repository = TrainingRepository(database_path)
analyzer = NoteAnalyzer()

with st.form("training_form", clear_on_submit=True):
    st.subheader("Добавить тренировку")
    col1, col2, col3 = st.columns(3)
    workout_date = col1.date_input("Дата", value=date.today())
    exercise = col1.text_input("Упражнение", placeholder="Например, приседания")
    sets = col2.number_input("Подходы", min_value=0, max_value=100, value=3)
    repetitions = col2.number_input("Повторения", min_value=0, max_value=1000, value=10)
    weight_kg = col2.number_input("Вес, кг", min_value=0.0, max_value=10000.0, value=20.0, step=2.5)
    duration_min = col3.number_input("Длительность, мин", min_value=0.0, max_value=1440.0, value=45.0)
    mood = col3.slider("Самочувствие", 1, 5, 3)
    note = st.text_area("Заметка после тренировки", placeholder="Как прошла тренировка?")
    submitted = st.form_submit_button("Сохранить")

if submitted:
    if not exercise.strip():
        st.error("Укажите упражнение")
    else:
        item = repository.add(TrainingCreate(date=workout_date, exercise=exercise.strip(), sets=sets, repetitions=repetitions, weight_kg=weight_kg, duration_min=duration_min, mood=mood, note=note))
        st.success(f"Тренировка сохранена. Объем: {item.volume_kg:.0f} кг")
        if note.strip():
            result = analyzer.analyze(note)
            st.info(f"Анализ заметки: {result['label']} ({result['source']})")

items = repository.list()
stats = repository.statistics()
metrics = st.columns(3)
metrics[0].metric("Тренировок", stats["training_count"])
metrics[1].metric("Общий объем", f"{stats['total_volume_kg']:.0f} кг")
metrics[2].metric("Среднее самочувствие", f"{stats['average_mood']:.1f}/5")

if items:
    frame = pd.DataFrame([item.model_dump() for item in items])
    frame["date"] = pd.to_datetime(frame["date"])
    st.subheader("Динамика нагрузки")
    chart = frame.sort_values("date").set_index("date")["volume_kg"]
    st.line_chart(chart)
    st.subheader("История тренировок")
    st.dataframe(frame[["date", "exercise", "sets", "repetitions", "weight_kg", "volume_kg", "mood", "note"]], use_container_width=True, hide_index=True)
else:
    st.info("Добавьте первую тренировку, чтобы увидеть статистику.")
