import hashlib
import os
import re
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Calculator, CalculatorArtifact
from .scale_registry import VERSIONED_KEYS


@transaction.atomic
def register_verified_artifact(manifest, payload, *, verified_run_id, verified_commit):
    """Internal service. Caller must independently authenticate CI provenance."""
    if not isinstance(manifest, dict) or set(manifest) != {"calculator", "sha256", "git_commit", "ci_run"}:
        raise ValidationError("Некорректный манифест.")
    digest = manifest["sha256"]
    commit = manifest["git_commit"]
    run = manifest["ci_run"]
    if (not isinstance(manifest["calculator"], str) or manifest["calculator"] not in VERSIONED_KEYS or
        not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest) or
        not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit) or
        type(run) is not int or run <= 0 or run != verified_run_id or commit != verified_commit):
        raise ValidationError("Манифест не соответствует проверенному запуску CI.")
    if not isinstance(payload, bytes) or not payload or hashlib.sha256(payload).hexdigest() != digest:
        raise ValidationError("Нарушена целостность сборки.")
    root = getattr(settings, "CALCULATOR_ARTIFACT_ROOT", os.environ.get("CALCULATOR_ARTIFACT_ROOT"))
    if not root:
        raise ValidationError("Хранилище сборок не настроено.")
    calculator = Calculator.objects.select_for_update().get(legacy_key=manifest["calculator"])
    existing = CalculatorArtifact.objects.filter(calculator=calculator, sha256=digest, git_commit=commit).first()
    if existing and (existing.git_commit != commit or existing.ci_run != run):
        raise ValidationError("Артефакт уже зарегистрирован с другими метаданными.")
    target = Path(root) / digest / "bundle.js"
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
        tmp.write(payload)
        temporary = Path(tmp.name)
    try:
        try:
            os.link(temporary, target)
        except FileExistsError:
            if target.read_bytes() != payload:
                raise ValidationError("Существующая сборка повреждена.")
    finally:
        temporary.unlink(missing_ok=True)
    return existing or CalculatorArtifact.objects.create(
        calculator=calculator, sha256=digest, git_commit=commit, ci_run=run)
