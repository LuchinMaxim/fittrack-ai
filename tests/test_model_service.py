from src.fittrack_ai.model_service import NoteAnalyzer


def test_fallback_analyzer_returns_structured_result():
    result = NoteAnalyzer(model_name="test-model", load_model=False).analyze("Было тяжело и я устал")
    assert result["label"] == "NEGATIVE"
    assert result["source"] == "fallback"
    assert result["model_name"] == "keyword-heuristic"
    assert result["score"] is None


def test_analyzer_uses_injected_classifier():
    analyzer = NoteAnalyzer(classifier=lambda text: [{"label": "POSITIVE", "score": 0.99}])
    result = analyzer.analyze("Отличная тренировка")
    assert result["label"] == "POSITIVE"
    assert result["source"] == "huggingface"
