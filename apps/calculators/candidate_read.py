import hashlib
import json
import re
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from .source_candidate import validate_source_candidate

def read_staged_candidate(revision, identity):
    root = getattr(settings, "CALCULATOR_CANDIDATE_ROOT", None)
    if not root or not isinstance(identity, str) or not re.fullmatch(r"[0-9a-f]{64}", identity):
        raise ValidationError("Некорректный идентификатор кандидата.")
    directory = Path(root) / identity
    try:
        with (directory / "receipt.json").open("rb") as stream:
            encoded = stream.read(4097)
        with (directory / "bundle.js").open("rb") as stream:
            payload = stream.read(8 * 1024 * 1024 + 1)
        if len(encoded) > 4096 or hashlib.sha256(encoded).hexdigest() != identity:
            raise ValueError("Invalid receipt")
        receipt = json.loads(encoded)
        if not isinstance(receipt, dict) or receipt.pop("revision_id", None) != revision.pk or receipt.pop("version", None) != revision.version:
            raise ValueError("Wrong revision")
    except (OSError, ValueError) as exc:
        raise ValidationError("Кандидат повреждён или относится к другой редакции.") from exc
    manifest = validate_source_candidate(revision, receipt, payload,
        verified_run_id=receipt.get("ci_run"), verified_base_commit=receipt.get("base_commit"))
    return manifest, payload
