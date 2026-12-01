"""POCUS content belongs to RevisionRecord.snapshot, never patient records."""
import re
from django.core.exceptions import ValidationError

RESULT_STATES = ("not_detected", "detected", "limited", "not_examined")
WINDOW_FIELDS = ("title", "side", "probe", "position", "marker", "plane",
                 "method", "quality", "findings", "limitations")

def validate_protocol(value):
    """Validate draft structure; clinical completeness is a separate review."""
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ValidationError("Неподдерживаемая схема POCUS.")
    windows = value.get("windows")
    if not isinstance(windows, list) or not windows:
        raise ValidationError("Добавьте окна исследования.")
    seen = set()
    for window in windows:
        if not isinstance(window, dict):
            raise ValidationError("Некорректное окно.")
        key = window.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key) or key in seen:
            raise ValidationError("Идентификаторы окон должны быть уникальными.")
        seen.add(key)
        for field in WINDOW_FIELDS:
            if not isinstance(window.get(field), str):
                raise ValidationError(f"Некорректное поле окна: {field}.")
        if not window["title"].strip():
            raise ValidationError("Укажите название окна.")
        if not isinstance(window.get("media", []), list):
            raise ValidationError("Некорректный список иллюстраций.")
    for field in ("study", "act"):
        if not isinstance(value.get(field), dict):
            raise ValidationError(f"Некорректный раздел: {field}.")
    if not isinstance(value.get("sources", []), list):
        raise ValidationError("Некорректный список источников.")
    return value
