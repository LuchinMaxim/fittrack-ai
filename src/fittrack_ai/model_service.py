"""Compact pre-trained Russian sentiment classifier."""
import os
import re
import logging
from threading import Lock

DEFAULT_MODEL = 'cointegrated/rubert-tiny-sentiment-balanced'

class NoteAnalyzer:
    def __init__(self, model_name=None, classifier=None, load_model=None):
        self.model_name = model_name or os.getenv('FITTRACK_MODEL', DEFAULT_MODEL)
        self._classifier = classifier
        self._enabled = load_model if load_model is not None else os.getenv('FITTRACK_LOAD_MODEL', 'true').lower() in {'true', '1', 'yes'}
        self._unavailable = False
        self._lock = Lock()

    def _load(self):
        if self._classifier is not None or self._unavailable or not self._enabled:
            return self._classifier
        with self._lock:
            if self._classifier is not None or self._unavailable:
                return self._classifier
            try:
                import torch
                from transformers import AutoModelForSequenceClassification, AutoTokenizer
                torch.set_num_threads(1)
                tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
                model.eval()
                def classify(text):
                    with torch.inference_mode():
                        inputs = tokenizer(text, return_tensors='pt', truncation=True, max_length=512)
                        scores = torch.sigmoid(model(**inputs).logits)[0]
                        index = int(scores.argmax())
                    return [{'label': model.config.id2label[index].upper(), 'score': float(scores[index])}]
                self._classifier = classify
            except Exception:
                logging.getLogger(__name__).exception('Pre-trained model unavailable')
                self._unavailable = True
        return self._classifier

    def analyze(self, text):
        if not text.strip() or len(text) > 2000:
            raise ValueError('text must contain 1-2000 characters')
        classifier = self._load()
        if classifier is not None:
            result = classifier(text)[0]
            return {'label': str(result['label']).upper(), 'score': round(float(result['score']), 4), 'source': 'huggingface', 'model_name': self.model_name}
        negative = bool(re.search(r'тяжел|тяжёл|боль|устал|плохо|разочар|pain|tired|bad', text.lower()))
        positive = bool(re.search(r'хорош|отлич|доволен|рад|good|great', text.lower()))
        label = 'NEUTRAL' if negative == positive else ('NEGATIVE' if negative else 'POSITIVE')
        return {'label': label, 'score': None, 'source': 'fallback', 'model_name': 'keyword-heuristic'}
