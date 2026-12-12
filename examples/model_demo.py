"""Small demonstration used for the model checkpoint."""

from src.fittrack_ai.model_service import NoteAnalyzer


if __name__ == "__main__":
    analyzer = NoteAnalyzer()
    examples = [
        "Тренировка прошла легко, самочувствие хорошее.",
        "Было тяжело, чувствую сильную усталость.",
    ]
    for text in examples:
        print(text)
        print(analyzer.analyze(text))
