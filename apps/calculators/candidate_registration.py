from django.core.exceptions import ValidationError
from django.db import transaction
from apps.relations.editorial import RevisionRecord
from .candidate_read import read_staged_candidate
from .artifact_registration import register_verified_artifact
from .models import CalculatorArtifact

@transaction.atomic
def register_staged_candidate(revision_id, identity):
    """Internal service; candidate storage must be writable only by trusted import."""
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    manifest, payload = read_staged_candidate(revision, identity)
    source = revision.snapshot["calculator_source_draft"]
    existing = CalculatorArtifact.objects.filter(calculator_id=revision.material_id,
        sha256=manifest["sha256"], git_commit=manifest["base_commit"]).first()
    if existing and (existing.source_sha256 != manifest["source_sha256"] or existing.source_text != source):
        raise ValidationError("Конфликт происхождения исходного кода.")
    artifact = register_verified_artifact(
        {"calculator": manifest["calculator"], "sha256": manifest["sha256"],
         "git_commit": manifest["base_commit"], "ci_run": manifest["ci_run"]},
        payload, verified_run_id=manifest["ci_run"], verified_commit=manifest["base_commit"])
    if not existing:
        artifact.source_sha256 = manifest["source_sha256"]
        artifact.source_text = source
        artifact.save(update_fields=["source_sha256", "source_text"])
    return artifact
