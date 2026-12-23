import json
from pathlib import Path


def load_entry(path):
    text = Path(path).read_text(encoding="utf-8")
    data = json.loads(text)
    return data


def validate_entry(data):
    errors = []
    if not isinstance(data, dict):
        return ["entry must be a JSON object"]
    name = data.get("name")
    url = data.get("url")
    purpose = data.get("purpose")
    if not isinstance(name, str) or not name.strip():
        errors.append("name must be a non-empty string")
    if not isinstance(url, str) or not url.strip():
        errors.append("url must be a non-empty string")
    elif not url.startswith("https://"):
        errors.append("url must start with https://")
    if not isinstance(purpose, str) or not purpose.strip():
        errors.append("purpose must be a non-empty string")
    return errors


def is_valid(data):
    return validate_entry(data) == []
