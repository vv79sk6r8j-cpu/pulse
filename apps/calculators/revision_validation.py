from django.core.exceptions import ValidationError

from .artifact_storage import read_verified_bundle
from .models import Calculator
from .scale_registry import VERSIONED_KEYS


def validate_calculator_revision(revision):
    if revision.namespace != "calculators":
        return
    key = Calculator.objects.filter(pk=revision.material_id).values_list("legacy_key", flat=True).first()
    if key not in VERSIONED_KEYS:
        return
    if key != "qSOFA" and not any(k in revision.snapshot for k in ("calculator_texts", "calculator_artifact", "calculator_source_draft")):
        return
    if "calculator_source_draft" in revision.snapshot:
        raise ValidationError("Изменённый исходник требует новой подтверждённой сборки.")
    from .editor import DEFAULT_TEXTS
    from .scale_texts import SCALE_TEXTS
    texts = revision.snapshot.get("calculator_texts")
    if not isinstance(texts, dict) or (key == "qSOFA" and set(texts) != set(DEFAULT_TEXTS)) or (key != "qSOFA" and not set(texts).issubset(SCALE_TEXTS.get(key, {}))):
        raise ValidationError("Заполните все тексты калькулятора.")
    if any(not isinstance(value, str) or not value.strip() or len(value) > 2000 for value in texts.values()):
        raise ValidationError("Некорректный текст калькулятора.")
    read_verified_bundle(revision)
