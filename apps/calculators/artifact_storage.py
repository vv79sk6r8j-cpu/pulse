import hashlib
import os
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from .artifacts import resolve_revision_artifact


def read_verified_bundle(revision):
    artifact = resolve_revision_artifact(revision)
    root = getattr(settings, "CALCULATOR_ARTIFACT_ROOT", os.environ.get("CALCULATOR_ARTIFACT_ROOT"))
    if not root:
        raise ValidationError("Хранилище сборок не настроено.")
    path = Path(root) / artifact.sha256 / "bundle.js"
    try:
        payload = path.read_bytes()
    except OSError as exc:
        raise ValidationError("Файл сборки недоступен.") from exc
    if hashlib.sha256(payload).hexdigest() != artifact.sha256:
        raise ValidationError("Нарушена целостность сборки.")
    return payload
