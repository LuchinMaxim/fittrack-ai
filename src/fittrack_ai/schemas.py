"""Pydantic schemas shared by the HTTP service and UI."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class TrainingCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, allow_inf_nan=False)
    date: date
    exercise: str = Field(min_length=1, max_length=120)
    sets: int = Field(ge=0, le=100)
    repetitions: int = Field(ge=0, le=1000)
    weight_kg: float = Field(ge=0, le=10000)
    duration_min: float = Field(default=0, ge=0, le=1440)
    mood: int = Field(default=3, ge=1, le=5)
    note: str = Field(default="", max_length=2000)


class Training(TrainingCreate):
    id: int
    volume_kg: float


class NoteRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=2000)


class NoteAnalysis(BaseModel):
    label: str
    score: float | None
    source: str
    model_name: str


class Statistics(BaseModel):
    training_count: int
    total_volume_kg: float
    average_mood: float
