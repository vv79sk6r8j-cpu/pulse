import hashlib
from django.core.exceptions import ValidationError

def source_build_request(revision):
    """Describe a saved draft without executing code or granting CI credentials."""
    if revision.namespace != "calculators" or revision.status not in ("draft", "changes"):
        raise ValidationError("Сборка доступна только для рабочего черновика.")
    from .models import Calculator
    from .scale_registry import SOURCE_PATHS
    key = Calculator.objects.filter(pk=revision.material_id).values_list("legacy_key", flat=True).first()
    if key not in SOURCE_PATHS:
        raise ValidationError("Сборка этого калькулятора не поддерживается.")
    source = revision.snapshot.get("calculator_source_draft")
    if not isinstance(source, str) or not source.strip():
        raise ValidationError("Нет изменённого исходника.")
    payload = source.encode("utf-8")
    if len(payload) > 48_000 or revision.snapshot.get("calculator_artifact") is not None:
        raise ValidationError("Некорректное состояние черновика сборки.")
    return {
        "revision_id": revision.pk,
        "version": revision.version,
        "calculator": key,
        "path": SOURCE_PATHS[key],
        "source_sha256": hashlib.sha256(payload).hexdigest(),
        "source": source,
    }
