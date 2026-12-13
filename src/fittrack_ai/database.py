"""Small SQLite repository for workout records."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Any
from contextlib import contextmanager

from .calculations import TrainingInput, training_volume
from .schemas import Training, TrainingCreate


class TrainingRepository:
    def __init__(self, path: str | Path = "fittrack.db") -> None:
        self.path = str(path)
        self._initialize()

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS trainings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    workout_date TEXT NOT NULL,
                    exercise TEXT NOT NULL,
                    sets INTEGER NOT NULL,
                    repetitions INTEGER NOT NULL,
                    weight_kg REAL NOT NULL,
                    duration_min REAL NOT NULL,
                    mood INTEGER NOT NULL,
                    note TEXT NOT NULL
                )"""
            )

    @staticmethod
    def _to_schema(row: Any) -> Training:
        return Training(
            id=row["id"], date=date.fromisoformat(row["workout_date"]),
            exercise=row["exercise"], sets=row["sets"],
            repetitions=row["repetitions"], weight_kg=row["weight_kg"],
            duration_min=row["duration_min"], mood=row["mood"],
            note=row["note"],
            volume_kg=training_volume(TrainingInput(row["sets"], row["repetitions"], row["weight_kg"], row["duration_min"])),
        )

    def add(self, item: TrainingCreate) -> Training:
        with self._connect() as connection:
            cursor = connection.execute(
                """INSERT INTO trainings
                (workout_date, exercise, sets, repetitions, weight_kg, duration_min, mood, note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (item.date.isoformat(), item.exercise, item.sets, item.repetitions,
                 item.weight_kg, item.duration_min, item.mood, item.note),
            )
            row = connection.execute("SELECT * FROM trainings WHERE id = ?", (cursor.lastrowid,)).fetchone()
            connection.commit()
        return self._to_schema(row)

    def list(self, limit: int = 10000, exercise: str | None = None) -> list[Training]:
        with self._connect() as connection:
            if exercise:
                rows = connection.execute(
                    "SELECT * FROM trainings WHERE exercise = ? ORDER BY workout_date DESC, id DESC LIMIT ?",
                    (exercise, limit),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM trainings ORDER BY workout_date DESC, id DESC LIMIT ?", (limit,)
                ).fetchall()
        return [self._to_schema(row) for row in rows]

    def statistics(self) -> dict[str, float | int]:
        with self._connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS count, COALESCE(SUM(sets * repetitions * weight_kg), 0) AS volume, COALESCE(AVG(mood), 0) AS mood FROM trainings").fetchone()
        return {
            "training_count": row['count'],
            "total_volume_kg": round(row['volume'], 2),
            "average_mood": round(row['mood'], 2),
        }

    def delete(self, identifier: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM trainings WHERE id = ?", (identifier,))
            connection.commit()
            return cursor.rowcount > 0
