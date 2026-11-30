import hashlib
import re
from django.core.exceptions import ValidationError
from .source_build_request import source_build_request

def validate_source_candidate(revision, manifest, payload, *, verified_run_id, verified_base_commit):
    """Check candidate identity only; caller must authenticate the CI run independently."""
    request = source_build_request(revision)
    keys = {"calculator", "source_sha256", "sha256", "base_commit", "ci_run"}
    if not isinstance(manifest, dict) or set(manifest) != keys:
        raise ValidationError("Некорректный манифест кандидата.")
    if (manifest["calculator"] != request["calculator"]
        or manifest["source_sha256"] != request["source_sha256"]
        or type(manifest["ci_run"]) is not int
        or manifest["ci_run"] <= 0
        or manifest["ci_run"] != verified_run_id
        or not isinstance(manifest["base_commit"], str)
        or not re.fullmatch(r"[0-9a-f]{40}", manifest["base_commit"])
        or manifest["base_commit"] != verified_base_commit):
        raise ValidationError("Сборка не соответствует текущему исходнику или запуску CI.")
    if (not isinstance(payload, bytes) or not payload or len(payload) > 8 * 1024 * 1024
        or hashlib.sha256(payload).hexdigest() != manifest["sha256"]):
        raise ValidationError("Нарушена целостность сборки кандидата.")
    return dict(manifest)
