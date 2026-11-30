import hashlib
import json
import os
import tempfile
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from apps.relations.editorial import RevisionRecord
from .candidate_import import fetch_source_candidate
from .source_candidate import validate_source_candidate

def _write_once(target, payload):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
        tmp.write(payload)
        temporary = Path(tmp.name)
    try:
        try:
            os.link(temporary, target)
        except FileExistsError:
            if target.read_bytes() != payload:
                raise ValidationError("Конфликт сохранённого кандидата.")
    finally:
        temporary.unlink(missing_ok=True)

def stage_source_candidate(revision_id, run_id, commit, token):
    """Quarantine candidate; never create a publishable CalculatorArtifact."""
    revision = RevisionRecord.objects.get(pk=revision_id)
    manifest, payload = fetch_source_candidate(revision, run_id, commit, token)
    with transaction.atomic():
        revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
        validate_source_candidate(revision, manifest, payload,
            verified_run_id=run_id, verified_base_commit=commit)
        root = getattr(settings, "CALCULATOR_CANDIDATE_ROOT", None)
        if not root:
            raise ValidationError("Хранилище кандидатов не настроено.")
        receipt = {**manifest, "revision_id": revision.pk, "version": revision.version}
        encoded = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
        identity = hashlib.sha256(encoded).hexdigest()
        directory = Path(root) / identity
        _write_once(directory / "bundle.js", payload)
        _write_once(directory / "receipt.json", encoded)
        return identity
