"""Record actual read-only model checks; do not turn fallback into an ML pass."""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://fittrack-ai-api.onrender.com'


def request(path, payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload else None
    req = Request(BASE + path, data=data, headers={'Content-Type': 'application/json; charset=utf-8'})
    with urlopen(req, timeout=90) as response:
        return json.load(response)


def verify():
    report = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'base_url': BASE,
              'health': request('/health'), 'examples': []}
    for text, expected in [
        ('Отличная тренировка, я доволен результатом', 'POSITIVE'),
        ('Всё плохо, я очень разочарован', 'NEGATIVE'),
        ('Выполнил три подхода приседаний по восемь повторений', 'NEUTRAL'),
    ]:
        start = time.monotonic()
        result = request('/analyze-note', {'text': text})
        row = {'text': text, 'expected_label': expected, 'response': result,
               'elapsed_seconds': round(time.monotonic() - start, 3)}
        report['examples'].append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)
        assert result['source'] == 'huggingface', 'Cloud inference fell back to rules'
        assert result['model_name'] == 'cointegrated/rubert-tiny-sentiment-balanced'
    report['model_status'] = request('/model-status')
    assert report['model_status']['ready'] is True
    (ROOT / 'docs/cloud_verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Cloud evidence saved', flush=True)


if __name__ == '__main__':
    verify()
