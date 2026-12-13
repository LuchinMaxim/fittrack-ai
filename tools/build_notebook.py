"""Build a portable Colab demonstration; no training or secret tokens needed."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(text):
    cells.append({'cell_type': 'markdown', 'metadata': {}, 'source': text.splitlines(True)})


def code(text):
    cells.append({'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': text.splitlines(True)})


md('''# FitTrack AI — демонстрация предварительно обученной модели
Контрольная точка курса «Программная инженерия». Выполните ячейки сверху вниз в Google Colab (CPU достаточно).

Модель: [cointegrated/rubert-tiny-sentiment-balanced](https://huggingface.co/cointegrated/rubert-tiny-sentiment-balanced).
Вход: короткая русскоязычная заметка. Выход: negative, neutral или positive и оценка класса.
Собственная модель не обучается. Формулы нагрузки и 1ПМ не относятся к ML.
''')
code('%pip -q install "transformers>=4.45,<5" "torch>=2.6,<3" pandas\n')
code('''import torch
import pandas as pd
from transformers import AutoTokenizer, AutoModelForSequenceClassification
MODEL_ID = "cointegrated/rubert-tiny-sentiment-balanced"
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_ID)
model.eval()
print("Модель загружена:", MODEL_ID)
print("Классы:", model.config.id2label)
''')
code('''def analyze(text):
    if not text.strip():
        raise ValueError("Введите непустой текст")
    with torch.inference_mode():
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
        scores = torch.sigmoid(model(**inputs).logits)[0]
        index = int(scores.argmax())
    return {"text": text, "label": model.config.id2label[index],
            "score": round(float(scores[index]), 4), "source": "huggingface"}
''')
md('''## Примеры и ручная проверка
Ниже небольшая авторская проверочная выборка, не заменяющая полноценный тестовый корпус.
Оценки sigmoid не обязаны суммироваться в 1. Score не является медицинской оценкой.
''')
code('''examples = [
    ("Отличная тренировка, я доволен результатом!", "positive"),
    ("Всё плохо, я очень разочарован", "negative"),
    ("Выполнил три подхода приседаний по восемь повторений", "neutral"),
    ("Прекрасное занятие, чувствую радость", "positive"),
    ("Ужасная тренировка, больше не хочу так заниматься", "negative"),
    ("Сегодня тренировка состоялась в 18 часов", "neutral"),
]
results = []
for text, expected in examples:
    result = analyze(text)
    result["expected"] = expected
    result["correct"] = result["label"] == expected
    results.append(result)
frame = pd.DataFrame(results)
display(frame)
print("Совпадений на этих примерах:", int(frame.correct.sum()), "из", len(frame))
''')
code('''# Измените текст и запустите ячейку повторно.
my_note = "Тренировка прошла хорошо, доволен прогрессом"
analyze(my_note)
''')
md('''## Связь с приложением
[Web](https://fittrack-ai-6c7ekxfbwetyiarrkanclg.streamlit.app/) · [API](https://fittrack-ai-api.onrender.com/docs) · [GitHub](https://github.com/LuchinMaxim/fittrack-ai)

Модель оценивает тональность заметки. Она не распознаёт травмы и не назначает нагрузку.
Для зачёта выполните ячейки, сохраните результаты в Colab и продемонстрируйте их преподавателю.
''')
ROOT.joinpath('notebooks').mkdir(exist_ok=True)
ROOT.joinpath('notebooks/model_demo.ipynb').write_text(json.dumps({'nbformat':4,'nbformat_minor':5,'metadata':{'colab':{'name':'FitTrack AI model demo'},'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}},'cells':cells},ensure_ascii=False,indent=2),encoding='utf-8')
