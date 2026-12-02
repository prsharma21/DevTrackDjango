import json
from pathlib import Path

from django.conf import settings


def _ensure_file(path: Path):
    if not path.exists():
        path.write_text('[]', encoding='utf-8')


def load_json(path: Path):
    _ensure_file(path)
    with open(path, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return []
    return data if isinstance(data, list) else []


def save_json(path: Path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def load_reporters():
    return load_json(settings.REPORTERS_FILE)


def save_reporters(reporters):
    save_json(settings.REPORTERS_FILE, reporters)


def load_issues():
    return load_json(settings.ISSUES_FILE)


def save_issues(issues):
    save_json(settings.ISSUES_FILE, issues)
