"""Adapter around a pre-trained Hugging Face text classifier."""

from __future__ import annotations

import os
import re
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from typing import Any


DEFAULT_MODEL = "blanchefort/rubert-base-cased-sentiment"


class NoteAnalyzer:
    """Lazy model wrapper with a local fallback for development and tests."""

    def __init__(self, model_name: str | None = None, classifier: Any = None, load_model: bool | None = None) -> None:
        self.model_name = model_name or os.getenv("FITTRACK_MODEL", DEFAULT_MODEL)
        self._classifier = classifier
        if load_model is None:
            load_model = os.getenv("FITTRACK_LOAD_MODEL", "true").lower() in {"1", "true", "yes"}
        self._load_model = load_model
        self._model_unavailable = False

    def _load(self) -> Any:
        if self._classifier is not None or self._model_unavailable:
            return self._classifier
        if not self._load_model:
            self._model_unavailable = True
            return None
        try:
            from transformers import pipeline
        except ImportError:
            self._model_unavailable = True
            return None
        try:
            # Do not let a cold cloud instance hang while it waits for model weights.
            timeout = float(os.getenv("FITTRACK_MODEL_TIMEOUT", "15"))
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(pipeline, "sentiment-analysis", model=self.model_name)
            try:
                self._classifier = future.result(timeout=timeout)
            finally:
                executor.shutdown(wait=False, cancel_futures=True)
        except (Exception, TimeoutError):
            # A cloud instance may start before model weights can be downloaded.
            # Keep the rest of the application available and use the fallback.
            self._classifier = None
            self._model_unavailable = True
        return self._classifier

    def analyze(self, text: str) -> dict[str, str | float]:
        if not text or not text.strip():
            raise ValueError("text must not be empty")
        classifier = self._load()
        if classifier is not None:
            result = classifier(text[:2000])[0]
            return {"label": str(result["label"]), "score": round(float(result["score"]), 4), "source": "huggingface", "model_name": self.model_name}
        lowered = text.lower()
        negative = bool(re.search(r"тяжел|боль|устал|плохо|разочар|pain|tired|bad", lowered))
        label = "NEGATIVE" if negative else "POSITIVE"
        return {"label": label, "score": 0.55, "source": "fallback", "model_name": self.model_name}
