"""FastAPI service for FitTrack AI."""

from fastapi import FastAPI

from .database import TrainingRepository
from .model_service import NoteAnalyzer
from .schemas import NoteAnalysis, NoteRequest, Statistics, Training, TrainingCreate
from .analytics import exercise_summary, training_advice, weekly_volume

def create_app(
    training_repository: TrainingRepository | None = None,
    note_analyzer: NoteAnalyzer | None = None,
) -> FastAPI:
    """Build the API with injectable services for tests and deployments."""
    application = FastAPI(title="FitTrack AI API", version="0.1.0")
    repository = training_repository or TrainingRepository()
    analyzer = note_analyzer or NoteAnalyzer()

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get('/model-status')
    def model_status() -> dict:
        """Model state only; this endpoint does not trigger weight loading."""
        return analyzer.status()

    @application.get("/")
    def root() -> dict[str, str]:
        return {
            "service": "FitTrack AI API",
            "docs": "/docs",
            "health": "/health",
        }

    @application.post("/trainings", response_model=Training, status_code=201)
    def create_training(training: TrainingCreate) -> Training:
        return repository.add(training)

    @application.get("/trainings", response_model=list[Training])
    def get_trainings() -> list[Training]:
        return repository.list()

    @application.get("/statistics", response_model=Statistics)
    def get_statistics() -> dict[str, float | int]:
        return repository.statistics()

    @application.post("/analyze-note", response_model=NoteAnalysis)
    def analyze_note(request: NoteRequest) -> dict[str, str | float]:
        return analyzer.analyze(request.text)

    @application.get('/analytics')
    def get_analytics() -> dict:
        items = repository.list()
        return {'weekly_volume': weekly_volume(items), 'exercises': exercise_summary(items), 'observations': training_advice(items)}

    return application


app = create_app()
