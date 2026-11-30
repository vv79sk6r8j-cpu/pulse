import re
from django.core.exceptions import ValidationError
from .models import CalculatorArtifact


def resolve_revision_artifact(revision):
    """Resolve the exact registered build; never fall back to another build."""
    snapshot = revision.snapshot
    pin = snapshot.get("calculator_artifact") if isinstance(snapshot, dict) else None
    if revision.namespace != "calculators" or not isinstance(pin, dict):
        raise ValidationError("Не указан артефакт редакции калькулятора.")
    if set(pin) != {"sha256", "git_commit"}:
        raise ValidationError("Некорректный формат артефакта.")
    for key, length in (("sha256", 64), ("git_commit", 40)):
        if not isinstance(pin[key], str) or not re.fullmatch(r"[0-9a-f]{%d}" % length, pin[key]):
            raise ValidationError("Некорректный идентификатор артефакта.")
    artifact = CalculatorArtifact.objects.filter(
        calculator_id=revision.material_id, sha256=pin["sha256"],
        git_commit=pin["git_commit"], ci_run__gt=0,
    ).first()
    if artifact is None:
        raise ValidationError("Артефакт не зарегистрирован для этого калькулятора.")
    return artifact
