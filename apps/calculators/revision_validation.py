from django.core.exceptions import ValidationError

from .artifact_storage import read_verified_bundle
from .models import Calculator


def validate_calculator_revision(revision):
    if revision.namespace != "calculators":
        return
    if not Calculator.objects.filter(pk=revision.material_id, legacy_key="qSOFA").exists():
        return
    if "calculator_source_draft" in revision.snapshot:
        raise ValidationError("Изменённый исходник требует новой подтверждённой сборки.")
    from .editor import DEFAULT_TEXTS
    texts = revision.snapshot.get("calculator_texts")
    if not isinstance(texts, dict) or set(texts) != set(DEFAULT_TEXTS):
        raise ValidationError("Заполните все тексты калькулятора.")
    if any(not isinstance(value, str) or not value.strip() or len(value) > 2000 for value in texts.values()):
        raise ValidationError("Некорректный текст калькулятора.")
    read_verified_bundle(revision)
