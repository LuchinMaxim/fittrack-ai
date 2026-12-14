"""Compact pre-trained Russian sentiment classifier."""
import os
import re
import logging
import time
from threading import Lock

DEFAULT_MODEL = 'cointegrated/rubert-tiny-sentiment-balanced'

class NoteAnalyzer:
    def __init__(self, model_name=None, classifier=None, load_model=None):
        self.model_name = model_name or os.getenv('FITTRACK_MODEL', DEFAULT_MODEL)
        self._classifier = classifier
        self._enabled = load_model if load_model is not None else os.getenv('FITTRACK_LOAD_MODEL', 'true').lower() in {'true', '1', 'yes'}
        self._unavailable = False
        self._lock = Lock()
        self._phase = 'ready' if classifier is not None else ('not_loaded' if self._enabled else 'disabled')
        self._last_error_type = None

    def status(self):
        """Expose operational state without disclosing user notes or credentials."""
        return {'model_name': self.model_name, 'enabled': self._enabled,
                'phase': self._phase, 'ready': self._classifier is not None,
                'last_error_type': self._last_error_type}

    def _stage(self, name):
        self._phase = name
        logging.getLogger(__name__).warning('ML_STAGE model=%s phase=%s', self.model_name, name)
        # Linux ru_maxrss is reported in KiB; this is a peak, not current usage.
        if os.name == 'posix':
            import resource
            import sys
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            scale = 1024 * 1024 if sys.platform == 'darwin' else 1024
            logging.getLogger(__name__).warning('ML_MEMORY phase=%s peak_rss_mb=%.1f', name, peak / scale)

    def _load(self):
        if self._classifier is not None or self._unavailable or not self._enabled:
            return self._classifier
        with self._lock:
            if self._classifier is not None or self._unavailable:
                return self._classifier
            try:
                started = time.monotonic()
                self._stage('importing_runtime')
                import torch
                logging.getLogger(__name__).warning('ML_RUNTIME torch=%s cuda=%s', torch.__version__, torch.version.cuda)
                from transformers import AutoModelForSequenceClassification, AutoTokenizer
                torch.set_num_threads(1)
                self._stage('loading_tokenizer')
                tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self._stage('loading_weights')
                model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
                model.eval()
                def classify(text):
                    with torch.inference_mode():
                        inputs = tokenizer(text, return_tensors='pt', truncation=True, max_length=512)
                        scores = torch.sigmoid(model(**inputs).logits)[0]
                        index = int(scores.argmax())
                    return [{'label': model.config.id2label[index].upper(), 'score': float(scores[index])}]
                self._classifier = classify
                self._stage('ready')
                logging.getLogger(__name__).warning('ML_READY elapsed_seconds=%.3f', time.monotonic() - started)
            except Exception as error:
                logging.getLogger(__name__).exception('Pre-trained model unavailable')
                self._unavailable = True
                self._last_error_type = type(error).__name__
                self._stage('failed')
        return self._classifier

    def analyze(self, text):
        if not text.strip() or len(text) > 2000:
            raise ValueError('text must contain 1-2000 characters')
        classifier = self._load()
        if classifier is not None:
            started = time.monotonic()
            logging.getLogger(__name__).warning('ML_INFERENCE_START model=%s', self.model_name)
            result = classifier(text)[0]
            logging.getLogger(__name__).warning('ML_INFERENCE_DONE elapsed_seconds=%.3f', time.monotonic() - started)
            return {'label': str(result['label']).upper(), 'score': round(float(result['score']), 4), 'source': 'huggingface', 'model_name': self.model_name}
        negative = bool(re.search(r'тяжел|тяжёл|боль|устал|плохо|разочар|pain|tired|bad', text.lower()))
        positive = bool(re.search(r'хорош|отлич|доволен|рад|good|great', text.lower()))
        label = 'NEUTRAL' if negative == positive else ('NEGATIVE' if negative else 'POSITIVE')
        return {'label': label, 'score': None, 'source': 'fallback', 'model_name': 'keyword-heuristic'}
